# Changelog

## Unreleased: repository cleanup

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
