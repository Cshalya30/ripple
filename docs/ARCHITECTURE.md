# Architecture

Ripple is one FastAPI process that serves a JSON API and the built React app from the same origin, backed by one SQLite
file. A deterministic simulation engine turns the business's records into a day-by-day forecast. A Monte Carlo layer re-runs
that engine with sampled customer delays to estimate risk.

## Component view

```mermaid
flowchart LR
  subgraph Browser
    SPA["React SPA<br/>TanStack Query · Zustand<br/>React Flow · SVG charts"]
    SPEECH["Browser speech API<br/>(mic and read-aloud)"]
  end

  subgraph "FastAPI process (one worker)"
    MW["Middleware<br/>CSRF header · 256 KB body limit<br/>error envelope"]
    AUTH["api/auth_routes<br/>login · sessions · demo sandboxes"]
    APP["api/app_routes<br/>Today · Engine · Book · Khata · Orders<br/>Inventory · Settings · Setup · Guard"]
    BANK["api/bank · morning · ca · tally<br/>limit · message · statements · Tally export"]
    VOICE["api/voice_routes<br/>Ripple Voice (experimental)"]
    SVC["services/<br/>runs · views · risk · fixes<br/>position · guard · munim · messages"]
    SIM["simulation/<br/>engine · validation<br/>transformations · comparison"]
    SNAP["snapshot/builder<br/>records to BusinessSnapshot"]
    INTAKE["intake/<br/>extractor · drafts"]
    REC["records/<br/>repo · importer · csv_importer · seed"]
    RISKW["Risk worker process<br/>(RISK_PROCESSES)"]
  end

  DB[("SQLite<br/>24 tables")]
  GROQ["Groq API<br/>(optional)"]
  BOLNA["Bolna API<br/>(optional, experimental)"]

  SPA -->|"/api, X-Ripple: 1, session cookie"| MW
  SPEECH -.-> SPA
  MW --> AUTH & APP & BANK & VOICE
  BANK --> SVC
  APP --> SVC
  SVC --> SNAP --> REC --> DB
  SVC --> SIM
  SVC --> RISKW --> SIM
  APP --> INTAKE --> GROQ
  SVC -->|"Ask Ripple"| GROQ
  VOICE --> BOLNA
  BOLNA -->|"/webhooks/bolna"| VOICE
  AUTH --> DB
  SVC --> DB
```

The same FastAPI app also serves `frontend/dist` (the built SPA), `robots.txt` and `sitemap.xml`.

## Module map

| Folder | Responsibility | Key files |
| --- | --- | --- |
| `backend/app/main.py` | App factory, middleware (CSRF header, body limit, gzip), error envelope, router mounting, static SPA, startup seeding | `main.py` |
| `backend/app/api/` | HTTP routes. Seven routers are mounted: auth, application, bank, morning message, CA, Tally export, voice. | `app_routes.py`, `auth_routes.py`, `bank_routes.py`, `morning_routes.py`, `ca_routes.py`, `tally_routes.py`, `voice_routes.py` |
| `backend/app/core/` | SQLite schema and helpers, sessions, roles, rate limiting | `db.py`, `auth.py` |
| `backend/app/records/` | All writes to business records; CSV import; demo seed | `repo.py`, `importer.py`, `csv_importer.py`, `seed.py` |
| `backend/app/snapshot/` | Turns records into a `BusinessSnapshot` (events, dependencies, stable IDs, hash) plus UI metadata | `builder.py` |
| `backend/app/simulation/` | The deterministic engine: schemas, validation, scheduler, scenario transforms, comparison, financing | `engine.py`, `schemas.py`, `validation.py`, `transformations.py` |
| `backend/app/services/` | Everything between a route and the engine: cached runs, derived position, UI view models, risk, fixes, Guard checks, Ask Ripple assistant, message templates | `runs.py`, `views.py`, `risk.py`, `position.py`, `fixes.py`, `guard.py`, `munim.py`, `messages.py` |
| `backend/app/intake/` | Free text to `BusinessFacts` with supporting quotes (Groq), in-memory drafts | `extractor.py`, `drafts.py`, `builder.py` |
| `backend/app/voice/` | Ripple Voice: Bolna client, guardrails, call service, webhook processing (experimental) | `service.py`, `guardrails.py`, `bolna_client.py` |
| `frontend/src/` | React app; see [frontend/README.md](../frontend/README.md) | `App.tsx`, `lib/api.ts`, `lib/queries.ts` |
| `scripts/` | Benchmark, docs generator, Bolna setup and webhook replay | `bench_engine.py`, `gen_docs.py` |
| `tests/`, `e2e/` | Backend tests (pytest) and browser scripts (Playwright) | `support.py`, `e2e/proof.mjs` |

## Records to forecast

```mermaid
flowchart TD
  R["Records<br/>invoices · orders · stock · recipes<br/>expenses · credit · settings"]
  B["snapshot/builder<br/>events + dependencies + stable IDs"]
  H["snapshot_hash<br/>(first 16 hex of SHA-256)"]
  V["simulation/validation<br/>cycles, references, limits (500 events)"]
  E["simulation/engine<br/>greedy day-by-day, cash never below zero"]
  D["services/runs.derive<br/>net position = cash minus dues fallen due and unpaid<br/>first shortfall, runway, buffer breach"]
  M["services/risk<br/>Monte Carlo: sample customer delays, re-run engine"]
  F["services/fixes<br/>edit a copy of the snapshot, re-run engine"]
  U["UI view models + Ask Ripple tools"]

  R --> B --> H --> V --> E --> D --> U
  E --> M --> U
  E --> F --> U
```

Invariant: every amount and date the UI shows comes from the engine or the records. The browser never computes money, and the
language model never produces a number that is not in a tool result.

### The dependency graph the builder creates

A sales order becomes a chain, and its receipt hangs off delivery. A purchase order is wired by the supplier's terms.

```mermaid
flowchart LR
  subgraph "Sales order"
    PS["PRODUCTION_START<br/>needs materials + production cost"] -->|"+ production days"| PC["PRODUCTION_COMPLETE"]
    PC --> DL["DELIVERY<br/>due = promised date"]
    DL -->|"+ customer terms days"| CR["CASH_RECEIPT"]
  end
```

```mermaid
flowchart LR
  subgraph "Purchase order, ADVANCE or ON_DELIVERY terms"
    P1["SUPPLIER_PAYMENT<br/>on its payment date"] -->|"+ supplier lead time"| A1["INVENTORY_ARRIVAL"]
  end
  subgraph "Purchase order, CREDIT terms"
    A2["INVENTORY_ARRIVAL<br/>on expected date"] -->|"+ supplier terms days"| P2["SUPPLIER_PAYMENT"]
  end
```

Open customer invoices become fixed-date `CASH_RECEIPT` events (promised date, else due date, else today if already overdue),
open supplier invoices become `SUPPLIER_PAYMENT` events on their due dates, and expenses become `OTHER_EXPENSE`
events. Credit facilities become a `CREDIT_DRAWDOWN` and `CREDIT_REPAYMENT`. See [ENGINE.md](ENGINE.md) for the scheduling rule.

## Request lifecycle: the owner opens Today

```mermaid
sequenceDiagram
  participant B as Browser
  participant M as Middleware
  participant R as api/app_routes
  participant A as core/auth
  participant S as services/runs
  participant K as risk jobs
  participant G as snapshot + engine
  participant DB as SQLite

  B->>M: GET /api/today (session cookie)
  M->>R: pass (reads need no CSRF header)
  R->>A: FINANCE dependency: resolve session, role, business_id
  A->>DB: session, user, business
  R->>S: baseline(business_id)
  alt cached for this data_version
    S-->>R: cached Run
  else cache miss
    S->>G: build snapshot, validate, simulate
    G->>DB: read records
    G-->>S: result + execution log
    S->>DB: store in sim_run
    S-->>R: Run
  end
  R->>K: risk result for this snapshot hash
  K-->>R: READY, COMPUTING or INSUFFICIENT_HISTORY
  R->>R: headline, do-today list, week strip, Guard brief, risk brief
  R-->>B: JSON (money fields removed for supervisors)
```

`GET /api/today` is `get_today` in `backend/app/api/app_routes.py`.

## Write path

Every record write goes through `records/repo.py`, which calls `bump_data_version`. The route then calls `after_write(business_id)`:
it drops the cached baseline, rebuilds and re-runs it, and queues a **debounced risk job two seconds later**. The next read
sees the new run. Because the cache, risk jobs, rate limits and intake drafts live in process memory, production runs **one
uvicorn worker and one replica**.

## Background work

- **Risk jobs.** Run in a worker process when `RISK_PROCESSES` is 1 or more, in the API process when it is 0 (used in tests and local runs). Results are cached by snapshot hash and scenario.
- **Voice poller.** When `BOLNA_API_KEY` is set, `main.py` starts a daemon thread that polls pending Bolna executions every 60 seconds as a fallback for a missed webhook.
- **Demo sandboxes.** Each "Open demo business" creates a private copy of the demo, deleted after 24 hours; the number of live sandboxes is capped by `MAX_SANDBOXES`. Expired ones are removed at startup.

## Deployment topology

```mermaid
flowchart LR
  U["Browser"] -->|HTTPS| P["Reverse proxy or platform router<br/>(Railway, Caddy, ...)"]
  P -->|HTTP| C["One container<br/>uvicorn, 1 worker<br/>FastAPI + built SPA"]
  C --- V[("Volume at /data<br/>ripple.db")]
  C -.-> G["Groq (optional)"]
  C -.-> BO["Bolna (optional)"]
```

One `Dockerfile` builds the frontend, installs the backend and runs `uvicorn backend.app.main:app`. `railway.json` points
Railway at it and uses `/api/health` as the health check. Use `TRUST_PROXY=1` and set `TRUSTED_PROXY_HOPS` to the number of
proxies in front, so rate limits count the real client address.
