# Ripple: one service. FastAPI serves the website at /, the app at /app and the API at /api, from the same address.

FROM node:22.24.0-slim AS web
WORKDIR /web
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/ ./
RUN npm run build

FROM node:22.24.0-slim AS site
WORKDIR /site
ENV ASTRO_TELEMETRY_DISABLED=1 PUBLIC_APP_URL=/app
COPY site/web/package.json site/web/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY site/web/ ./
RUN npm run build

FROM python:3.14.5-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 \
    DATABASE_URL=/data/ripple.db FRONTEND_DIST=/app/frontend/dist SITE_DIST=/app/site/dist
WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/ backend/
COPY --from=web /web/dist frontend/dist
COPY --from=site /site/dist site/dist
RUN mkdir -p /data
EXPOSE 8000
# One worker: rate limits, caches and intake drafts live in process memory.
# --no-proxy-headers: uvicorn must not rewrite the client address or scheme from X-Forwarded-* (it was told to trust every sender).
# The app reads those headers in one place, core/auth.py (client_ip, request_is_https), governed by TRUST_PROXY and TRUSTED_PROXY_HOPS.
# Runs as root on purpose: a Railway volume is mounted root-owned, and a non-root user cannot write to it. /data is not made world-writable.
CMD ["sh", "-c", "mkdir -p /data && exec uvicorn backend.app.main:app --host 0.0.0.0 --port ${PORT:-8000} --no-proxy-headers"]
