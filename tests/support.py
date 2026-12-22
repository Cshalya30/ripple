"""Shared test setup: a fixed 'today', an in-memory database, no AI provider."""
import os

os.environ["DATABASE_URL"] = ":memory:"
os.environ["RIPPLE_TODAY"] = "2026-10-14"
os.environ.pop("GROQ_API_KEY", None)
os.environ["ASSISTANT_PROVIDER"] = "none"  # Munim also reads .env; keep it on templates in tests
# The app has no built-in demo password (the source is public); the tests set one so they can sign in to the shared demo accounts.
DEMO_PASSWORD = "ripple-demo-2026"
os.environ["DEMO_PASSWORD"] = DEMO_PASSWORD
os.environ["RIPPLE_ENV_FILE"] = ""  # never read a developer's own .env in tests
# Every signed_in() re-enters app startup. Many tests edit the shared demo and expect it to stay edited for the next test, so the
# self-heal is off here; tests/test_security.py turns it on explicitly.
os.environ["SHARED_DEMO_RESEED_HOURS"] = "0"
os.environ["DEMO_SEED"] = "legacy_textile"  # the suite pins the legacy demo; test_carton_seed.py covers carton
os.environ.pop("TRUST_PROXY", None)
os.environ.pop("TRUSTED_PROXY_HOPS", None)
os.environ.setdefault("RISK_SAMPLES", "40")
os.environ.setdefault("RISK_DRIVER_SAMPLES", "10")
os.environ.setdefault("RISK_FIX_SAMPLES", "20")
os.environ.setdefault("RISK_PROCESSES", "0")
os.environ.setdefault("RISK_WORKERS", "8")

from fastapi.testclient import TestClient  # noqa: E402

from backend.app.main import app  # noqa: E402

HEADERS = {"X-Ripple": "1"}


def client() -> TestClient:
    from backend.app.core.auth import limiter
    limiter._hits.clear()  # tests create many sessions from one address
    return TestClient(app, headers=HEADERS)


def signed_in(email: str = "owner@ripple.demo") -> TestClient:
    c = client()
    c.__enter__()  # runs startup (demo seed)
    response = c.post("/api/auth/login", json={"email": email, "password": DEMO_PASSWORD})
    assert response.status_code == 200, response.text
    return c


def sandbox() -> TestClient:
    c = client()
    c.__enter__()
    response = c.post("/api/auth/demo")
    assert response.status_code == 200, response.text
    return c
