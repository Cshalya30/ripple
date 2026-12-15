# Changelog

## Unreleased

### Polish

- Added: Dependabot, CI concurrency and job timeouts, README contact slot, `main` branch badge.
- Changed: the shell, Today, Book, Khata and the voice-call dialog read their strings from `lib/i18n.ts` (English, Tamil, Hindi); a vitest check keeps the three dictionaries in step. The UI claim stays "partial".
- Added: a startup warning when the app looks deployed and `PUBLIC_BASE_URL` is unset (link previews would have no image).
- Changed: `.env` is loaded once at startup (`core/env.py`); real environment variables win; Munim's private `.env` reader is removed.

### Security fixes before the public demo

- Fixed: the shared demo business could be replaced or wiped through `/api/data/load-demo`, `/api/setup/approve` and `/api/setup/csv/approve`. Every destructive or bulk route now refuses the shared demo (`SHARED_DEMO_PROTECTED`): those three plus the business, money, recurring-expense and facility settings, and placing voice calls. The guard moved to `core/auth.py` (`not_shared_demo`, `SHARED_DEMO_BUSINESS`).
- Changed: the shared demo accounts (`owner@`, `accountant@`, `supervisor@ripple.demo`) have **no built-in password**. They accept a password only when `DEMO_PASSWORD` is set; otherwise the answer is the same as for a wrong password. "Open demo business" is unaffected. A leftover `DEMO_PASSWORD` change now also re-hashes the stored password at startup.
- Added: the shared demo is restored to its seeded state when its records changed, at startup and every `SHARED_DEMO_RESEED_HOURS` (default 24, 0 = off). `data_version` only ever increases. New column `business.seeded_data_version`.
- Fixed: forwarded headers were trusted from any sender. The Docker image starts uvicorn with `--no-proxy-headers`; `client_ip` and the new `request_is_https` in `core/auth.py` are the only readers, and believe `X-Forwarded-*` only when `TRUST_PROXY=1`. The Bolna webhook allowlist, HSTS and the session cookie's `Secure` flag use them.
- Added: `GET /api/debug/ip` (off unless `RIPPLE_DEBUG_IP=1`) to check `TRUSTED_PROXY_HOPS` behind a platform proxy.
- Fixed: the Bolna webhook token is compared in constant time and masked in uvicorn's access log.
- Changed: the invite response carries `Cache-Control: no-store`.
- Fixed docs: the running server does not serve `/docs`; `docs/openapi.json` is the reference.

### Repository cleanup

- Removed the non-functional "RipplePay" gateway tab and its CSS.
- Removed dead legacy backend modules (`api/{routes,forecast,importer,store,config,models}.py`, `assistant/`) and the dependencies only they used (langchain, openpyxl, python-multipart, faster-whisper).
- Removed hackathon audit artefacts, applied patches, stale design docs and the Postman collection (all kept on the `archive/hackathon-2026` branch and the `hackathon-final` tag).
- Fixed: `PATCH /api/parties/{id}` with `{"name": null}` returned 500; it is now a 422.
- Fixed: voice calls from demo and sandbox businesses are refused unless `DEMO_PHONE_OVERRIDE` is set.
- Changed: tax references now cite Section 37(2)(g) of the Income-tax Act, 2025 (earlier 43B(h)); all statute references carry a `TODO(CA)`.
- Changed: `DEMO_PASSWORD` has no default in `.env.example`; an empty value falls back to the built-in default instead of an empty password.
- Changed: dependencies and Docker base images are pinned; hackathon-round test files renamed.
- Added: CI, docs (`docs/ARCHITECTURE.md`, `DATA_MODEL.md`, `API.md`, `openapi.json`, `KNOWN_ISSUES.md`), screenshots, `scripts/gen_docs.py`, `LICENSE`, `SECURITY.md`, `CONTRIBUTING.md`, issue and PR templates.
- Rewrote the README.

## v0.1: hackathon build

The version submitted at the M#2026 hackathon (tag `hackathon-final`): Today, Engine, Book, Khata, Orders, Inventory,
Settings, Guard, the Munim assistant, CSV import and the experimental Ripple Voice add-on.
