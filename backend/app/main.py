from __future__ import annotations

import hashlib
import base64
import json
import logging
import os
import re
import time
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.gzip import GZipMiddleware
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, PlainTextResponse
from pydantic import ValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.requests import ClientDisconnect

from .core.env import load_env_file

load_env_file()  # before the imports below, several of which read settings when they load

from .api import app_routes, auth_routes, bank_routes, ca_routes, morning_routes, tally_routes, voice_routes  # noqa: E402
from .core.auth import client_ip, request_is_https, trust_proxy, trusted_hops
from .intake.builder import SnapshotBuildError
from .intake.extractor import ExtractionError
from .simulation.validation import SimulationValidationError
from .snapshot.builder import SnapshotBuilderError
from .records import csv_importer, tally
from .services import demo as demo_service
from .services import morning as morning_service
from .voice import service as voice_service

log = logging.getLogger("ripple")
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")


def looks_deployed() -> bool:
    """True on a hosting platform or in a container, or when RIPPLE_ENV=production; false on a developer's machine."""
    markers = ("RAILWAY_ENVIRONMENT", "RENDER", "FLY_APP_NAME", "KUBERNETES_SERVICE_HOST")
    return os.getenv("RIPPLE_ENV") == "production" or any(os.getenv(m) for m in markers) or Path("/.dockerenv").exists()


def warn_if_previews_will_have_no_image() -> bool:
    """og:image is only absolute when PUBLIC_BASE_URL starts with http, and link previews (WhatsApp, LinkedIn) need an absolute URL."""
    if os.getenv("PUBLIC_BASE_URL", "").startswith("http") or not looks_deployed():
        return False
    log.warning("startup: PUBLIC_BASE_URL is not set, so link previews on WhatsApp and LinkedIn will show no image. "
                "Set it to the public URL, for example https://your-app.example.com")
    return True


class RedactWebhookToken(logging.Filter):
    """The Bolna webhook secret travels in the query string, so uvicorn's access log would print it. Mask it in every argument."""

    PATTERN = re.compile(r"(?i)([?&]token=)[^&\s\"]*")

    def filter(self, record: logging.LogRecord) -> bool:
        if isinstance(record.msg, str):
            record.msg = self.PATTERN.sub(self._mask, record.msg)
        if isinstance(record.args, tuple):
            record.args = tuple(self.PATTERN.sub(self._mask, a) if isinstance(a, str) else a for a in record.args)
        return True

    @staticmethod
    def _mask(match: "re.Match[str]") -> str:
        return match.group(1) + "[redacted]"


logging.getLogger("uvicorn.access").addFilter(RedactWebhookToken())

MAX_BODY_BYTES = 256 * 1024
# Uploads need more room than JSON does. Only these two paths get it, and the reader behind each has the same limit.
UPLOAD_BYTES = {"/api/tally/preview": tally.MAX_BYTES, "/api/setup/csv/preview": csv_importer.MAX_BYTES}


def body_limit(path: str) -> int:
    return UPLOAD_BYTES.get(path, MAX_BODY_BYTES)


APP_TITLE = "Ripple API"
DIST = Path(os.getenv("FRONTEND_DIST", str(Path(__file__).resolve().parents[2] / "frontend" / "dist")))
# The public website (site/web, built). When set, it is served at / and the app stays at /app. The Docker image sets it; unset, / opens the app.
SITE_DIST = Path(os.environ["SITE_DIST"]) if os.getenv("SITE_DIST") else None
CSP = ("default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self'{scripts}; "
       "font-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'")


@asynccontextmanager
async def lifespan(_: FastAPI):
    auth_routes.ensure_demo()
    removed = auth_routes.cleanup_sandboxes()
    log.info("startup: demo ready, %s expired sandboxes removed", removed)
    log.info("startup: TRUST_PROXY=%s TRUSTED_PROXY_HOPS=%s (forwarded headers %s)", int(trust_proxy()), trusted_hops(),
             "trusted" if trust_proxy() else "ignored")
    warn_if_previews_will_have_no_image()
    voice_service.start_background_poller()  # no-op without BOLNA_API_KEY (e.g. in tests)
    demo_service.start_reseeder()  # self-heal for the shared demo; SHARED_DEMO_RESEED_HOURS=0 turns it off
    morning_service.start()  # writes each business's morning message at the time it chose
    yield
    morning_service.stop()
    demo_service.stop_reseeder()
    voice_service.stop_background_poller()


class BodyLimit:
    """Refuses a write whose body is over the limit, counting the bytes as they arrive.

    The Content-Length header is only a claim; a body sent in chunks has none, so the claim check alone let an 8 MB body through."""

    def __init__(self, inner) -> None:
        self.inner = inner

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope["method"] not in ("POST", "PUT", "PATCH", "DELETE") or not scope["path"].startswith("/api/"):
            return await self.inner(scope, receive, send)
        limit = body_limit(scope["path"])
        seen = 0
        refused = False

        async def counted():
            nonlocal seen, refused
            message = await receive()
            if message["type"] == "http.request" and not refused:
                seen += len(message.get("body", b""))
                if seen > limit:
                    # Answer now and tell the app the client is gone, so the handler never runs on a half-read body.
                    refused = True
                    body = json.dumps({"error": {"code": "BODY_TOO_LARGE", "details": {"max_bytes": limit}}}).encode()
                    await send({"type": "http.response.start", "status": 413,
                                "headers": [(b"content-type", b"application/json"), (b"content-length", str(len(body)).encode()), (b"cache-control", b"no-store")]})
                    await send({"type": "http.response.body", "body": body})
                    return {"type": "http.disconnect"}
            return message

        async def guarded_send(message):
            if not refused:
                await send(message)

        try:
            await self.inner(scope, counted, guarded_send)
        except ClientDisconnect:
            if not refused:  # when refused, the "gone" client is the one invented above
                raise


class SelectiveGzip:
    """Compresses text (pages, scripts, styles, JSON) but never fonts or images, which are already compressed.
    Without this the app shell was about 580 KB of script sent raw, slow on a phone connection."""

    TEXT_SUFFIXES = (".js", ".css", ".svg", ".json", ".html", ".txt", ".xml", ".map")

    def __init__(self, inner, minimum_size: int = 1024) -> None:
        self.inner = inner
        self.gzip = GZipMiddleware(inner, minimum_size=minimum_size)

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.inner(scope, receive, send)
        path = scope["path"]
        last = path.rsplit("/", 1)[-1]
        is_file = "." in last
        compress = path.startswith("/api/") or not is_file or path.endswith(self.TEXT_SUFFIXES)
        return await (self.gzip if compress else self.inner)(scope, receive, send)


app = FastAPI(title=APP_TITLE, lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)

origins = [o.strip() for o in os.getenv("ALLOWED_ORIGINS", "").split(",") if o.strip()]
if origins:
    app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=True,
                       allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"], allow_headers=["Content-Type", "X-Ripple"])


@app.middleware("http")
async def guard(request: Request, call_next):
    started = time.perf_counter()
    path = request.url.path
    if path.startswith("/api/") and request.method in ("POST", "PUT", "PATCH", "DELETE"):
        # CSRF: a custom header forces a CORS preflight, which other origins fail.
        if request.headers.get("x-ripple") != "1":
            return _envelope(403, "MISSING_CSRF_HEADER", None)
        length = request.headers.get("content-length")
        if length and length.isdigit() and int(length) > body_limit(path):
            return _envelope(413, "BODY_TOO_LARGE", {"max_bytes": body_limit(path)})
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "camera=(), geolocation=(), microphone=(self)"
    if request_is_https(request):
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"  # only ever sent over HTTPS
    if not path.startswith("/api/"):
        response.headers.setdefault("Content-Security-Policy", CSP.format(scripts=""))  # the website's page sets its own
    else:
        response.headers["Cache-Control"] = "no-store"
        log.info("%s %s %s %.0fms", request.method, path, response.status_code, (time.perf_counter() - started) * 1000)
    return response


def _envelope(status: int, code: str, details) -> JSONResponse:
    return JSONResponse(status_code=status, content={"error": {"code": code, "details": jsonable_encoder(details)}})


@app.exception_handler(SimulationValidationError)
async def simulation_validation_error_handler(_: Request, exc: SimulationValidationError) -> JSONResponse:
    return _envelope(422, exc.code, exc.details)


@app.exception_handler(SnapshotBuilderError)
async def builder_error_handler(_: Request, exc: SnapshotBuilderError) -> JSONResponse:
    return _envelope(422, exc.code, exc.details)


@app.exception_handler(RequestValidationError)
async def request_validation_error_handler(_: Request, exc: RequestValidationError) -> JSONResponse:
    return _envelope(422, "VALIDATION_ERROR", _safe_errors(exc))


@app.exception_handler(ValidationError)
async def pydantic_validation_error_handler(_: Request, exc: ValidationError) -> JSONResponse:
    return _envelope(422, "VALIDATION_ERROR", [{k: v for k, v in e.items() if k in ("loc", "msg", "type")} for e in exc.errors()])


@app.exception_handler(ExtractionError)
async def extraction_error_handler(_: Request, exc: ExtractionError) -> JSONResponse:
    return _envelope(502 if exc.status is None else exc.status, exc.code, {"message": str(exc)})


@app.exception_handler(SnapshotBuildError)
async def snapshot_build_error_handler(_: Request, exc: SnapshotBuildError) -> JSONResponse:
    return _envelope(422, "SNAPSHOT_NOT_READY", exc.issues)


@app.exception_handler(StarletteHTTPException)
async def http_error_handler(_: Request, exc: StarletteHTTPException) -> JSONResponse:
    detail = exc.detail
    if isinstance(detail, dict) and "code" in detail:
        code = detail["code"]
        details = {k: v for k, v in detail.items() if k != "code"} or None
    else:
        code = {404: "NOT_FOUND", 405: "METHOD_NOT_ALLOWED"}.get(exc.status_code, "HTTP_ERROR")
        details = None
    response = _envelope(exc.status_code, code, details)
    for key, value in (getattr(exc, "headers", None) or {}).items():
        response.headers[key] = value
    return response


@app.exception_handler(Exception)
async def unhandled(_: Request, exc: Exception) -> JSONResponse:
    log.exception("unhandled error", exc_info=exc)
    return _envelope(500, "INTERNAL_ERROR", None)


def _safe_errors(exc: RequestValidationError) -> list[dict]:
    details: list[dict] = []
    for error in exc.errors():
        safe = {key: value for key, value in error.items() if key not in ("ctx", "input", "url")}
        if "ctx" in error:
            safe["ctx"] = {key: str(value) for key, value in error["ctx"].items()}
        details.append(safe)
    return details


@app.get("/api/health")
@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/debug/ip", include_in_schema=False)
async def debug_ip(request: Request) -> dict[str, object]:
    """What this app sees of the client address, to confirm TRUSTED_PROXY_HOPS behind a platform proxy. Off unless RIPPLE_DEBUG_IP=1."""
    if os.getenv("RIPPLE_DEBUG_IP") != "1":
        raise HTTPException(status_code=404, detail={"code": "NOT_FOUND"})
    return {
        "client_ip": client_ip(request), "https": request_is_https(request),
        "peer": request.client.host if request.client else None,
        "x_forwarded_for": request.headers.get("x-forwarded-for"), "x_forwarded_proto": request.headers.get("x-forwarded-proto"),
        "trust_proxy": trust_proxy(), "trusted_proxy_hops": trusted_hops(),
    }


app.add_middleware(BodyLimit)
app.add_middleware(SelectiveGzip)
app.include_router(auth_routes.router, prefix="/api")
app.include_router(app_routes.router, prefix="/api")
app.include_router(bank_routes.router, prefix="/api")
app.include_router(morning_routes.router, prefix="/api")
app.include_router(ca_routes.router, prefix="/api")
app.include_router(tally_routes.router, prefix="/api")
app.include_router(voice_routes.router, prefix="/api")
app.include_router(voice_routes.webhook_router)  # no /api prefix: Bolna cannot send the CSRF header that guards /api/*


@app.api_route("/api/{rest:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"], include_in_schema=False)
async def api_not_found(rest: str):
    raise HTTPException(status_code=404, detail={"code": "NOT_FOUND"})


NEWLINE = chr(10)
PUBLIC_PAGES = ("login", "privacy", "terms")  # the only pages a search engine should know about
KNOWN_PAGES = {"", "login", "setup", "privacy", "terms"}
APP_SCREENS = {"today", "engine", "book", "khata", "orders", "inventory", "bank", "ask", "everything", "clients", "import", "settings"}


def _public_base(request: Request) -> str:
    """Absolute site address for sitemaps and share images. Set PUBLIC_BASE_URL in production; otherwise the address the request used."""
    configured = os.getenv("PUBLIC_BASE_URL", "").strip().rstrip("/")
    if configured.startswith(("http://", "https://")):
        return configured
    return str(request.base_url).rstrip("/")


@app.get("/robots.txt", include_in_schema=False)
async def robots(request: Request):
    lines = ["User-agent: *", "Allow: /", "Disallow: /app/", "Disallow: /api/", "Disallow: /setup", f"Sitemap: {_public_base(request)}/sitemap.xml", ""]
    body = NEWLINE.join(lines)
    return PlainTextResponse(body, headers={"Cache-Control": "public, max-age=3600"})


@app.get("/sitemap.xml", include_in_schema=False)
async def sitemap(request: Request):
    base = _public_base(request)
    urls = "".join(f"<url><loc>{base}/{page}</loc></url>" for page in (("", "everything") if SITE_DIST else ()) + PUBLIC_PAGES)
    body = NEWLINE.join(['<?xml version="1.0" encoding="UTF-8"?>', f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>', ""])
    return Response(body, media_type="application/xml", headers={"Cache-Control": "public, max-age=3600"})


def _page_status(path: str) -> int:
    """The app is one HTML shell; the address decides whether it is a real page. Unknown addresses get a real 404 status."""
    trimmed = path.strip("/")
    if trimmed in KNOWN_PAGES:
        return 200
    if trimmed == "app" or (trimmed.startswith("app/") and (trimmed[4:] in APP_SCREENS or re.fullmatch(r"clients/[\w-]{1,80}", trimmed[4:]))):
        return 200
    return 404


def _site_page(page: str = "") -> HTMLResponse | None:
    """One of the website's pages: the home page, or a folder with its own index.html. Its few inline scripts are allowed by their hash, so no other inline script can run."""
    file = (SITE_DIST / page / "index.html").resolve()
    if not file.is_file() or not file.is_relative_to(SITE_DIST.resolve()):
        return None
    html = file.read_text(encoding="utf-8")
    hashes = {base64.b64encode(hashlib.sha256(code.encode()).digest()).decode() for code in re.findall(r"<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>", html, re.S)}
    scripts = "".join(f" 'sha256-{h}'" for h in sorted(hashes))
    return HTMLResponse(html, headers={"Cache-Control": "no-cache", "Content-Security-Policy": CSP.format(scripts=scripts)})


def _site_file(path: str) -> FileResponse | None:
    candidate = (SITE_DIST / path).resolve()
    if not candidate.is_file() or SITE_DIST.resolve() not in candidate.parents:
        return None
    age = "max-age=31536000, immutable" if path.startswith("_astro/") else "max-age=86400"  # only _astro names change with the content
    return FileResponse(candidate, headers={"Cache-Control": f"public, {age}"})


@app.api_route("/{path:path}", methods=["GET", "HEAD"], include_in_schema=False)
async def spa(path: str, request: Request):
    if SITE_DIST and (SITE_DIST / "index.html").is_file():
        if (page := _site_page(path)) is not None:
            return page
        if (found := _site_file(path)) is not None:
            return found
    if not DIST.exists():
        return JSONResponse({"status": "API running. Build the frontend (npm run build) to serve the app here."})
    candidate = (DIST / path).resolve()
    if path and candidate.is_file() and DIST.resolve() in candidate.parents:
        headers = {"Cache-Control": "public, max-age=31536000, immutable"} if "/assets/" in f"/{path}" else {}
        return FileResponse(candidate, headers=headers)
    # A missing file (something with an extension, or under /assets) is a plain 404, not the app: scanners and broken links see the truth.
    last = path.rstrip("/").rsplit("/", 1)[-1]
    if path.startswith("assets/") or "." in last:
        return PlainTextResponse("Not found", status_code=404)
    index = DIST / "index.html"
    html = index.read_text(encoding="utf-8").replace("%PUBLIC_URL%", os.getenv("PUBLIC_BASE_URL", "").strip().rstrip("/") if os.getenv("PUBLIC_BASE_URL", "").startswith("http") else "")
    return HTMLResponse(html, status_code=_page_status(path), headers={"Cache-Control": "no-cache"})
