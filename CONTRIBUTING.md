# Contributing

## Branches and commits

- Branch from `main`: `feature/<short-name>`, `fix/<short-name>`, `docs/<short-name>`. Open a pull request; do not push to `main`.
- Small, logical commits with a clear subject line in the imperative ("Reject a null party name on PATCH").
- Never rewrite published history, and never delete the `hackathon-final` tag or the `archive/hackathon-2026` branch.

## Setup

```bash
python -m pip install -r requirements-dev.txt
uvicorn backend.app.main:app --reload      # http://127.0.0.1:8000, demo business seeded on start
cd frontend && npm ci && npm run dev       # http://localhost:5173, proxies /api to :8000
```

## Before you open a pull request

```bash
python -m pytest tests -q                  # backend (several minutes: it runs the engine many times)
cd frontend && npm run build && npm test   # tsc -b is the type check
```

Do not skip, delete or weaken a test to get green. A bug fix comes with a test that fails without it.

## Rules that are easy to break

- **Money is integer paise.** Name every money field `*_paise`; the supervisor filter hides exactly those keys. Rates are basis points. Convert to rupees only in `frontend/src/lib/format.ts`.
- **Numbers come from the engine or the records.** No money or forecast maths in the browser or in a language model.
- **Scope every query by `principal.business_id`.** Never take a business id from the request.
- **Every write to records** goes through `records/repo.py` (which bumps the data version), and the route then calls `after_write(business_id)`.
- **The engine stays deterministic** and allocation-light. No randomness inside `simulation/`; sampling belongs in `services/risk.py`.
- Do not describe the risk engine as AI or ML: it is a Monte Carlo simulation.
- New UI strings go into all three languages in `frontend/src/lib/i18n.ts`.
- Tax or legal references need a `TODO(CA): verify` until a chartered accountant has checked them.

## Regenerating docs

`python -m scripts.gen_docs` refreshes `docs/openapi.json` and the generated tables in `docs/API.md` and `docs/DATA_MODEL.md`.
