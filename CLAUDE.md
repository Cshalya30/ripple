# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

Ripple: a FastAPI + React app that keeps a small manufacturer's khata (parties, invoices, orders, stock, payments) and
plays the business forward day by day with a deterministic simulation engine to find cash shortfalls and fixes.
`README.md` has the product overview, screens, env vars and deployment; `docs/` has the architecture, data model, engine and
API references; `CONTRIBUTING.md` has the rules for changes.

The hackathon-era repository is preserved on the `archive/hackathon-2026` branch and the `hackathon-final` tag. Never delete
either, and never rewrite published history.

## Brand rules + rollback rules (rebrand, Dec 2026 – 5 Feb 2027)

Spec lives in `/rebrand-kit` (start with `README.md`, `DECISIONS.md`, `ROLLBACK.md`, `DONE.md`). PRs go to `rebrand/main`
only, one branch per prompt (`rebrand/NN-name`). Never force-push, never `reset --hard`, never delete tags, old CSS, old
components or the `legacy_textile` seed before 5 Feb. Migrations additive only. Every visual change must keep
`VITE_BRAND=legacy` rendering the old UI. Never write simulation, Monte Carlo, seed, run id, AI-powered, or "k" amounts
on owner screens.

Locked decisions (DECISIONS.md 1-18, summarised):
- Segment everywhere: small corrugated box / carton makers on bank CC limits, Peenya first. No textile words in rebrand.
- The core idea is the ripple chain: late invoice → kraft not bought → order slips → CC limit crossed on a date → two moves.
- Light "Ledger" content theme is the default; the old dark look becomes "Night". Content stays flat.
- Brand layer A/B/C (`[data-brand]`, `VITE_BRAND` / `PUBLIC_BRAND`); default rebrand direction A Kraft Board.
- Grain is a bookend, not wallpaper: site hero, one divider band, closing CTA, app login hero, deck cover/divider/close.
  Never behind numbers, tables, charts or long text.
- SIGNATURE colour is never text on LIGHT. Buttons are SIGNATURE fill + DARK text. Red only means "money short on a date".
- Anek type family (Latin, Kannada, Devanagari, Tamil); no monospace on owner/CA/banker screens.
- Money: `en-IN` grouping in every UI language, exact rupees, never "k", true minus U+2212 plus a word.
- Five destinations: Today · Collect & Pay · Orders & Stock · Bank & CA · Ask Munim. Engine only via "See why".
- Honest labels: schedule and shortfall = calculation; probability = simulation over past delays; Munim = wording only.
- No dark patterns, no AI images, no stock, no fake logos or quotes; Kannada strings signed by a native speaker.
- Simulated personas in `rebrand-kit/reference/` are never quoted anywhere public.

Where the brand lives in code: `frontend/src/brand/` (tokens, brands A/B/C, effects, `bridge.css` mapping the legacy
variable names to Ledger, devices, `/_brand` preview). Rebrand code is reached only through `__BRAND__ !== 'legacy'`
checks that fold away at build time; keep it that way (the legacy bundle must contain no brand code or assets).

## Commands

```
# Backend (from the repo root; the module path is backend.app.main)
python -m pip install -r requirements-dev.txt   # requirements.txt plus pytest
uvicorn backend.app.main:app --reload          # http://127.0.0.1:8000, SQLite at data/ripple.db, demo seeded on start
                                               # (loads ./.env at startup; real env vars win; RIPPLE_ENV_FILE overrides the path)

# Frontend
cd frontend && npm ci
npm run dev                                     # :5173, proxies /api to 127.0.0.1:8000
npm run build                                   # tsc -b && vite build -> frontend/dist (FastAPI serves it at /)
npx vitest run                                  # all frontend tests
npx vitest run src/lib/format.test.ts           # one file

# Backend tests (pytest; tests import `support`, and pytest puts tests/ on the path). The full run takes several minutes.
python -m pytest tests -q
python -m pytest tests/test_ripple_api.py -k SecurityTests -q       # one class / name pattern
python -m pytest tests/test_ripple_api.py::SecurityTests::test_name # one exact test

# Other
cd e2e && npm ci && node smoke.mjs ../docs/assets/screens   # browser smoke against a running server (RIPPLE_URL, BROWSER_PATH)
python -m scripts.bench_engine                 # engine and risk timings on the demo data
python -m scripts.gen_docs                     # refresh docs/openapi.json and the generated tables in docs/API.md and DATA_MODEL.md
python fixtures/simulation/generate_examples.py
```

Vite cannot build or test from a path containing `#`; use a copy at a plain path if needed.
There is no linter configured; TypeScript is `strict`, and `npm run build` is the type check.

## Architecture

### Backend request flow

`backend/app/main.py` mounts three routers: `api/auth_routes.py` (login, sessions, demo sandboxes), `api/app_routes.py`
(everything else, ~1.8k lines) and `api/voice_routes.py` (Ripple Voice, experimental; its Bolna webhook sits outside `/api`).
It also adds a middleware that rejects any `/api` write without an `X-Ripple: 1` header (CSRF) or with a body over 256 KB,
and maps every exception to the envelope `{"error": {"code", "details"}}`. Raise `HTTPException(detail={"code": ..., ...})`
to produce a coded error.

The legacy modules from the hackathon build (`api/{routes,forecast,importer,models,store,config}.py`, `assistant/`) have been
removed; they live on the archive branch. Make changes in `app_routes.py`, `services/` and `frontend/src/lib/`.

### Auth and tenancy (`core/auth.py`)

- Route dependencies `ANYONE`, `FINANCE`, `OWNER` (built by `require(...)`) resolve a `Principal`, which carries the
  role and `business_id`. Always scope SQL by `principal.business_id`; never take a business ID from the request.
- Supervisors must not see money. `for_role(principal, payload)` / `redact_amounts` strip every key ending in
  `_paise` (and `value`, `cost`). **Name every money field `*_paise`**, or it leaks to supervisors.
- Rate limiting goes through the in-process `limiter` / `limit_ai`. Because rate limits, the run cache, risk jobs and
  intake drafts all live in process memory, production runs one uvicorn worker and one replica.

### Data → snapshot → engine pipeline

1. **Records** (`core/db.py` schema, `records/repo.py` writes): standard-library `sqlite3`, using the
   `query`/`query_one`/`insert`/`update` helpers and the `tx()` context manager. All money is integer paise. Every write
   must call `bump_data_version`.
2. **After a write**, the route calls `after_write(business_id)` in `app_routes.py`. That invalidates the cached run,
   rebuilds the baseline, and queues a debounced risk job two seconds later.
3. **Snapshot** (`snapshot/builder.py`): turns records into a `BusinessSnapshot` with stable IDs and a
   `snapshot_hash`.
4. **Engine** (`simulation/`): a deterministic greedy daily policy under contract `simulation.contract.v1`
   (`docs/engine/CONTRACT.md`, `docs/ENGINE.md`). Results carry `engine_version` and `schema_version`, and the optional
   `execution_log` feeds the Decisions view. The engine must stay deterministic and allocation-light (~10 ms per run).
   Scenarios use the transformations in `transformations.py`, and `comparison.py` diffs baseline against scenario.
5. **Runs** (`services/runs.py`): a cached baseline keyed by data version; every run is persisted in `sim_run`.
   `services/views.py` derives the Today, Network and Flow payloads from a run.
6. **Risk** (`services/risk.py`): not a model. It samples each customer's payment delay from their history and re-runs
   the same engine (Monte Carlo). It runs in a worker process (`RISK_PROCESSES`; 0 = in-process) via `risk.jobs`.
   Never call it AI or ML.
7. **Fixes** (`services/fixes.py`): every candidate fix is evaluated by an actual engine run on an edited snapshot copy.
   Its commercial terms are hardcoded illustrative defaults.

Invariant: every amount and date shown in the UI comes from the engine or the records. Don't compute money or
forecasts in the browser or in an LLM.

### Intake, Munim (LLM, Groq) and Voice

- `intake/`: free text → `BusinessFacts` with supporting quotes (`extractor.py`, Groq) → draft (`drafts.py`, in
  memory) → user approval → `records/importer.py`. Without `GROQ_API_KEY`, only reviewed facts are accepted.
- `services/munim.py`: the assistant. It has read-only tools only, and a grounding check rejects any number that is
  not in the tool results. Without a key, it falls back to templates. `services/messages.py` holds the fixed
  en/ta/hi WhatsApp templates.
- `voice/` (Ripple Voice, experimental, never run against a live Bolna account): demo and sandbox businesses may only dial
  `DEMO_PHONE_OVERRIDE`. Docs in `docs/voice/`.

### Frontend (`frontend/src`)

React 18 + Vite + TanStack Query + Zustand. All HTTP goes through `lib/api.ts`, which adds `X-Ripple: 1` and throws
`ApiError(status, code, details)`; query and mutation hooks live in `lib/queries.ts`, and shared types in
`lib/types.ts`. `lib/format.ts` is the only place paise become rupees (rebrand builds route through `lib/money.ts`,
which shares `fixtures/inr_cases.json` with its Python twin `backend/app/format_inr.py`). Pages live in `pages/` (routes `/app/*`
plus `/setup`), the Engine screen's views (Network, Flow, Decisions, with the Timeline scrubber and Inspector) live in
`engine/`, and the Risk & Finance tab lives in `guard/`. Flow layout is computed on the server. Charts are hand-drawn SVG.
UI strings are in `lib/i18n.ts` (en/ta/hi); voice input accepts 10 language codes (`lib/voice.ts`).

### Tests

`tests/support.py` sets env vars before importing the app (in-memory DB, `RIPPLE_TODAY=2026-10-14`, no Groq, small
risk sample counts, `RISK_PROCESSES=0`). Any test that touches the app, database or API must import from `support`
before importing from `backend`; pure engine and intake tests don't need it. Use `signed_in(email)` for a demo-account
client or `sandbox()` for a private demo copy. Engine tests use the fixtures in `fixtures/simulation/`. Do not skip, delete
or weaken tests to get green.
