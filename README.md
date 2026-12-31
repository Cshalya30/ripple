<div align="center">

<img src="frontend/public/og-image.png" alt="Ripple: see the day your bank limit breaks, and three ways out" width="720">

# Ripple

**Ripple reads the records a factory already keeps, shows the day the bank limit breaks, and gives three ways out: Chase, Cash or Hold. A separate 12-month plan gets the numbers ready before asking the bank.**

To run it on a laptop: `python start.py`. To show it to somebody: [START_HERE.md](START_HERE.md). To put it online: [Put it online](#put-it-online).

[![CI](https://github.com/Cshalya30/ripple/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Cshalya30/ripple/actions/workflows/ci.yml?query=branch%3Amain)
![Python 3.14](https://img.shields.io/badge/python-3.14-blue)
![Node 22](https://img.shields.io/badge/node-22-green)
![License: proprietary](https://img.shields.io/badge/license-proprietary-lightgrey)

</div>

Ripple keeps a small manufacturer's khata (customers, suppliers, invoices, orders, stock, payments) and then **plays the
business forward day by day** with a deterministic engine. It shows the day cash first runs short, why, and what would fix
it: each candidate fix is checked by re-running the engine, not by a rule of thumb. A Monte Carlo layer estimates how likely
a shortfall is, using each customer's own payment history.

> **Status: pre-pilot.** Ripple has no users or customers yet. The demo business is synthetic data. See
> [Status and known limitations](#status-and-known-limitations).

---

## See it

<img src="docs/assets/screens/readme-website.jpg" alt="The website: One late payment can stop your factory. A sunny valley with a highway, a factory and wind turbines">

<table>
<tr>
<td width="50%"><b>Scroll, and the cash line crosses the limit</b><br><img src="docs/assets/screens/readme-film.jpg" alt="The website's film: on Monday 18 January the steel is bought and the account is 1,39,550 rupees over the limit"></td>
<td width="50%"><b>The app: three ways out</b><br><img src="docs/assets/screens/readme-today.jpg" alt="Today in the app: the short day, with Chase, Cash and Hold"></td>
</tr>
<tr>
<td width="50%"><b>One message at 6:58 AM</b><br><img src="docs/assets/screens/readme-message.jpg" alt="The morning message, beside a chart of the bank limit"></td>
<td width="50%"><b>Ready to ask the bank</b><br><img src="docs/assets/screens/readme-bank.jpg" alt="Ready to ask the bank, in the app"></td>
</tr>
</table>

All figures are samples.

## The problem

Picture a small factory that buys steel, makes brackets and plates, and runs on a bank cash-credit limit and its own
funds. (This is an illustration, not a customer.) Customers pay late: the Recordent 2026 SME receivables report, as covered by
the press ([Media Brief](https://mediabrief.com/recordent-report-highlights-working-capital-stress-for-indian-smes-as-average-overdue-receivables-cross-%E2%82%B93-83-crore/),
[Telangana Today](https://telanganatoday.com/indian-msmes-face-mounting-delayed-payments-recordent-report-reveals)),
puts the average invoice payment cycle for Indian MSMEs at **73 days**, against a legal limit of 45 days (Section 15,
MSMED Act, 2006) and credit periods that are mostly 0 to 30 days. We have not read the report itself.

Every morning the owner has to decide how much cash to arrange this week, whom to chase, which supplier to stretch (the
raw-material supplier cannot be stretched), and which customer's order to push or hold. Today that is decided in their head,
in Tally and on WhatsApp.

### The sample factory (the one on the website)

Sample figures. The bank limit is ₹40,00,000. Buyer A owes ₹1,45,000, due 15 January 2027, and usually pays 12 days late. A steel lot for ₹3,20,000 has to be
paid on Monday 18 January.

| | What Ripple shows |
| --- | --- |
| Buy the steel on 18 January | ₹1,39,550 over the limit |
| **Cash** | Arrange ₹1,39,550 by Monday 18 January |
| **Chase** | If Buyer A pays by 18 January, ₹5,450 is left |
| **Hold** | Buy on Wednesday 20 January. Order SO-0112 leaves 2 days late |

Each answer is shown as enough only after the engine has been run again with it. `tests/test_sample_factory.py` checks these figures, and that the website works
them out the same way.

Buyer D is also overdue (₹1,20,000), but that bill is not enough on its own, so Ripple lists it separately. Hold works because ₹2,10,000 comes in from Buyer B
on 20 January. If every bill were paid on time, ₹5,450 would be left on 18 January; the forecast uses how late each buyer usually pays.

An older made-up business is still in the code because many tests use it. It is not offered anywhere in the app.

---

## What Ripple does today

All of this is built and covered by tests, except where marked experimental.

| Screen | What it does |
| --- | --- |
| **Today** (with a bank limit) | One screen: how much of the limit is used, the short day ("Short on Monday", ₹1,39,550 over), the next 14 days, and Chase, Cash or Hold. |
| **Ready to ask the bank** | A separate plan for the next 12 months with the owner's own guesses, and a two-page PDF. Not a loan offer; no bank has checked it. |
| **Bank** | Limit, drawing power, room left each day, and the monthly stock statement: editable, "Draft for CA review", Excel and PDF. |
| **Bring your records** | A Tally export or an Excel sheet. PDF bills and other billing software are being built. From Tally it reads Bills Receivable, Bills Payable and Stock Summary (Excel or XML), previews first, and lists every row it did not understand. Not yet tested on a real factory's file. |
| **Morning message** | Written at a set time (6:58 AM by default) in English, Kannada and Hindi. A person presses send. |
| **Everything** | All 39 features on one screen, each two taps or fewer from Today. |
| **CA view** *(not offered on the sign-in page)* | A CA who was added by a client sees that client's stock statement and warnings. |
| **Today** | Also: cash, to receive, to pay, and a "Do today" list. The buyer to chase for the limit comes first; bills that are overdue but not enough on their own are marked so. |
| **Day by day** | The simulation made visible. *Network* shows who owes what; *Flow* is every order and payment on a timeline; *Decisions* shows why each thing happened or waited on each day. A what-if bar shows the difference. |
| **The next 90 days** | *Position* (the runway chart, why the dip happens, ways to fix it), *Risk & Finance* (the Monte Carlo result, drivers, flagged entries, "if I pay this"), *Ledger*. Fixes that keep the account inside the limit are listed first; the rest sit under "Helps, but not enough". |
| **Khata** | Customers and suppliers with exposure, payment history, 45-day MSME clock and a party drawer. **Remind** opens a reminder in English, Tamil or Hindi with an Open in WhatsApp link; **Record payment**; CSV import. |
| **Orders** | Sales and purchase orders through their stages, and **"Can I take this order?"**: add a hypothetical order and re-run the engine. |
| **Inventory** | Materials, products, recipes (bill of materials with wastage), stock movements and what is short for confirmed orders. |
| **Ask Ripple** | A grounded assistant: it answers cash questions from read-only tools and can open views or draft reminders. See [Ask Ripple](#ask-ripple-the-grounded-assistant). |
| **Guard** | The payment check ("if I make this payment, what happens?"), and review of suspicious entries: duplicates, overpayments, unusual amounts, cash rules, bounced and stale cheques. Statute references in it are flagged for CA review. |
| **Setup** | Describe the business in text (read by Groq, shown with the quotes it relied on, approved by the owner) or import a CSV. |
| **Ripple Voice** *(experimental)* | A Bolna-powered reminder call to a customer, only after explicit owner approval and inside a call window. Never run against a live Bolna account. See [docs/voice](docs/voice/). |

## Where it is going

This is roadmap, **not built**:

- Cash-aware order priority: which order to push first, given the cash it releases.
- Sending WhatsApp messages by itself. What the official API needs and costs is in [docs/WHATSAPP_API.md](docs/WHATSAPP_API.md).
- A live connection to Tally. Today it is an exported file.
- CMA draft for the CA.

---

## How it works

```mermaid
flowchart LR
  R["Records<br/>orders · invoices · stock<br/>recipes · expenses · credit"] --> S["Snapshot builder<br/>events + dependencies"]
  S --> G["Greedy day-by-day engine<br/>deterministic"]
  G --> P["Position<br/>net = cash − dues fallen due"]
  G --> M["Monte Carlo risk<br/>sampled customer delays"]
  G --> F["Fixes and scenarios<br/>edit a copy, re-run"]
  P & M & F --> U["Today · Engine · Book<br/>Ask Ripple"]
```

**Rule: every amount and date on screen comes from the engine or the records.** The browser does not compute money, and the
assistant may not say a number it did not get from a tool.

### 1. Records become a dependency graph

`snapshot/builder.py` turns the records into events with dependencies and a stable hash. A sales order is a chain; a purchase
order is wired by the supplier's terms.

```mermaid
flowchart LR
  PS["PRODUCTION_START"] -->|"+ production days"| PC["PRODUCTION_COMPLETE"] --> DL["DELIVERY"] -->|"+ customer terms"| CR["CASH_RECEIPT"]
```

```mermaid
flowchart LR
  P1["SUPPLIER_PAYMENT"] -->|"+ lead time"| A1["INVENTORY_ARRIVAL"]
  A2["INVENTORY_ARRIVAL"] -->|"+ supplier terms"| P2["SUPPLIER_PAYMENT"]
```

Advance and on-delivery purchase orders pay first and then wait for the goods (top); credit purchase orders receive the goods
and then pay after the supplier's terms (bottom). Open customer invoices become fixed-date receipts, supplier bills become
payments on their due dates, and expenses and credit drawdowns and repayments are events too. Cycles are rejected, and a
snapshot is capped at 500 events.

### 2. The engine is deterministic and greedy

For each day, the engine repeatedly runs the feasible event that sorts first, until nothing more can run:

1. **Group:** inflows (receipts, arrivals, drawdowns), then goods movement (production complete, delivery), then outflows (supplier payments, expenses, production start, repayments).
2. Within a group: lower **order priority**, then lower **event priority**, then earlier **due date**, then the event id.

An event runs only when its date has come and its dependencies are satisfied. **Cash never goes below zero**: a payment that
cannot be afforded is *blocked* with a recorded reason and retried the next day, and a later event that is affordable may run
in the meantime.

Why greedy and not an optimiser: an owner can follow why each payment waited, the same data always gives the same answer, a
run takes about 10 ms, and every rule is easy to test. The price is that the schedule is not guaranteed optimal, and the
500-event cap bounds the size of business it can represent.

The "shortfall" the owner sees is derived afterwards in `services/runs.py`: **net position = engine cash − payments that have
fallen due but could not be paid**. It can go below zero even though cash cannot. Details: [docs/ENGINE.md](docs/ENGINE.md).

### 3. Risk is a Monte Carlo simulation, not AI

Ripple does not use a trained model for risk. For each customer it takes their own paid-invoice delays (paid date minus due
date), then runs the engine hundreds of times with sampled delays:

- A customer with `n` paid invoices draws from their own history with weight `n / (n + 5)`, otherwise from every customer's pooled history. A new customer therefore starts from the pool.
- **200 samples** by default. Overdue invoices only draw delays at least as long as they are already late.
- Outputs: the chance of a shortfall within 30, 60 and 90 days, and **p10 / p50 / p90** net position per day.
- **Drivers:** the engine is re-run on the same draws with only one customer paying on terms; their share of the expected shortfall is what disappears.
- Needs **at least 20 paid customer invoices** in total, otherwise it says `INSUFFICIENT_HISTORY` and shows no probability.
- Only customer receipts are uncertain. Supplier dates, production and expenses are **not** sampled, so the number means "if customers keep paying the way they have".

Illustration (not a demo figure): a customer with `n = 10` paid invoices is drawn from their own list with probability 10/15
and from the business-wide pool otherwise, so the sampler leans on their own habit without ignoring the business's. If their
open invoice is already 12 days late, only delays of 12 days or more can be drawn for it.

### Fix terms are illustrative defaults

Candidate fixes are built in `services/fixes.py` and each is judged by an engine run on an edited copy of the snapshot. The
commercial terms start as **illustrative defaults, not negotiated or market terms**: a 2% early-payment discount, a 90%
invoice-finance advance at 1.5% per 30 days, a 10-day supplier extension and a 30% customer deposit. Each business can change them
in Settings.

### Ask Ripple, the grounded assistant

Ask Ripple answers from **15 read-only tools**: `get_position`, `get_runway`, `explain_day`, `explain_event`, `get_risk`,
`get_guard`, `top_owed`, `get_party`, `list_due`, `run_scenario`, `list_fixes`, `draft_message`, `inventory_status`,
`glossary`, `open_view`. It cannot change any record.

**Grounding check:** every number in a reply must appear in a tool result from the same turn (single digits are exempt).
If not, the model is asked once to rewrite, and if it still fails Ripple shows a template answer built from the same tools and
labels it as one. Without a `GROQ_API_KEY`, Ask Ripple always answers from templates. The default model is Groq's
`openai/gpt-oss-120b`.

---

## Architecture

```mermaid
flowchart LR
  SPA["React SPA"] -->|"/api · X-Ripple: 1 · session cookie"| API["FastAPI<br/>auth · app · voice routers"]
  API --> SV["services/"]
  SV --> SN["snapshot/"] --> RC["records/"] --> DB[("SQLite")]
  SV --> SIM["simulation/"]
  SV --> RW["risk worker process"] --> SIM
  API --> IN["intake/"] --> GQ["Groq (optional)"]
  SV -->|Ask Ripple| GQ
  API --> VO["voice/"] <--> BO["Bolna (optional, experimental)"]
  SPA -.-> SP["Browser speech API"]
```

```mermaid
sequenceDiagram
  participant B as Browser
  participant A as FastAPI
  participant R as Run cache
  participant E as Snapshot and engine
  B->>A: GET /api/today (session cookie)
  A->>A: resolve user, role, business_id
  A->>R: baseline(business_id)
  alt cached for this data version
    R-->>A: cached run
  else miss
    R->>E: build snapshot, validate, simulate
    E-->>R: result and execution log (stored in sim_run)
    R-->>A: run
  end
  A->>A: headline, do-today list, week strip, risk and Guard briefs
  A-->>B: JSON (money removed for supervisors)
```

| Folder | Responsibility |
| --- | --- |
| `backend/app/api/` | Routes: `auth_routes.py`, `app_routes.py`, `voice_routes.py` |
| `backend/app/core/` | SQLite schema and helpers, sessions, roles, rate limits |
| `backend/app/records/` | Every write to business records; CSV import; demo seed |
| `backend/app/snapshot/` | Records to `BusinessSnapshot` |
| `backend/app/simulation/` | The deterministic engine, validation, scenarios, comparison |
| `backend/app/services/` | Cached runs, derived position, risk, fixes, Guard, Ask Ripple, message templates |
| `backend/app/intake/` | Free text to business facts, in-memory drafts |
| `backend/app/voice/` | Ripple Voice (experimental) |
| `frontend/src/` | React app ([frontend/README.md](frontend/README.md)) |

More: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Data model

SQLite with 20 tables. **Money is integer paise** (₹1,25,000 is `12500000`), rates are **basis points**, quantities are
integers in a base unit. Integers keep money sums exact; floating point cannot. Relationships are logical (no declared foreign
keys, enforced in application code) and every query is scoped by `business_id`.

```mermaid
erDiagram
  business ||--o{ user : has
  business ||--o{ party : has
  user ||--o{ session : opens
  party ||--o{ invoice : "billed / owes"
  party ||--o{ sales_order : "customer"
  party ||--o{ purchase_order : "supplier"
  sales_order ||--o{ invoice : "order_id"
  invoice ||--o{ txn : "paid by"
  product ||--o{ recipe_line : needs
  material ||--o{ recipe_line : "used in"
  material ||--o{ purchase_order : buys
  business ||--o{ credit_facility : has
  business ||--o{ sim_run : stores
  business ||--o{ risk_run : stores
```

The rest of the tables are `stock_movement`, `recurring_expense`, `scheduled_expense`, `assistant_turn`, `guard_review`
and `voice_call`. Every table and column: [docs/DATA_MODEL.md](docs/DATA_MODEL.md).

## Tech stack

| Layer | Choice (version) | Why | Trade-off |
| --- | --- | --- | --- |
| API | FastAPI 0.168.1, Pydantic 2.13.5, uvicorn 0.57.0 | Typed request models and automatic OpenAPI; fast enough for a 10 ms engine | One process, because state is in memory |
| Database | SQLite (standard-library `sqlite3`) | Zero set-up, one file, enough at this scale | Single node; would move to Postgres with real migrations before multiple replicas |
| Engine | Plain Python, no numeric library | Small, allocation-light, deterministic, easy to audit | Not an optimiser |
| UI | React 18.3.1, TypeScript 5.6 (strict), Vite 5.4 | Familiar and type-checked | |
| Data fetching / state | TanStack Query 5.104, Zustand 5.0 | Server state cached by key; a small client store | |
| Routing | React Router 6.30 | Stable | An advisory needs v7 to fix (see [Known issues](docs/KNOWN_ISSUES.md)) |
| Flow diagram | @xyflow/react 12.12 | The Engine's flow view; layout is computed on the server | |
| i18n | i18next 26 + react-i18next | UI in English, Tamil and Hindi (partial) | Three UI languages only; some screens and server-written sentences are still English |
| Palette and dialogs | cmdk 1.1, Radix Dialog and Popover | Accessible primitives | |
| Charts | Hand-drawn SVG | A few chart types with exact control over the runway, fan and markers; no extra dependency | More code to maintain than a library |
| LLM | Groq: `openai/gpt-oss-20b` for intake, `openai/gpt-oss-120b` for Ask Ripple | Low latency and cost for short, tool-using answers | A hosted dependency; both features fall back to reviewed facts and templates without a key |
| Voice calls | Bolna | Hindi voice agent with webhooks | **Experimental**, never run against a live account |
| Deployment | One Docker container, on an Azure virtual machine or Railway | Website, app and API on one address, a volume for SQLite | Single replica |

## API overview

Three routers; every route is under `/api` except the Bolna webhook. Full tables: [docs/API.md](docs/API.md). OpenAPI:
[docs/openapi.json](docs/openapi.json) (the running server does not serve `/docs`).

| Group | Main endpoints | Who |
| --- | --- | --- |
| Auth | `POST /api/auth/login`, `/auth/demo`, `/auth/signup`, `GET /api/me`, `/sessions` | public / any role |
| Today and Book | `GET /api/today`, `/book/summary`, `/alerts`, `/risk/forecast`, `/fixes` | owner, accountant (alerts: any role) |
| Engine | `GET /api/engine/run`, `/engine/graph`, `/engine/day/{day}`, `POST /engine/scenario`, `/fixes/evaluate`, `/orders/what-if` | owner, accountant |
| Records | `/api/parties`, `/invoices`, `/transactions`, `/sales-orders`, `/purchase-orders`, `/materials`, `/recipes/{id}`, `/stock-movements` | owner, accountant (stock, order stages: any role) |
| Guard | `GET /api/guard`, `POST /guard/payment-check`, `/guard/flags/review` | owner, accountant |
| Setup | `POST /api/setup/draft`, `/setup/approve`, `/setup/csv/preview`, `/setup/csv/approve` | owner |
| Ask Ripple | `POST /api/assistant/chat` | any role |
| Engine as a pure function | `POST /api/simulation/run`, `/simulation/compare` | owner, accountant |
| Voice (experimental) | `/api/voice/calls`, `POST /webhooks/bolna` | owner, accountant; webhook by secret token |

## Security and data handling

- Sessions are cookies set by the server; roles are **owner**, **accountant** and **supervisor**. Supervisors never receive money: every response is stripped of keys ending `_paise`.
- Every query is scoped by the signed-in user's `business_id`, never one sent by the client.
- Writes need an `X-Ripple: 1` header (CSRF defence) and bodies are limited to 256 KB.
- Login, demo creation, AI calls and engine endpoints are rate limited (in process memory).
- "Open demo business" creates a private copy of the demo, deleted after 24 hours.
- Ripple stores only what the owner enters or imports. **There is no bank connection.**
- Ripple makes no compliance or certification claims. Report vulnerabilities as described in [SECURITY.md](SECURITY.md).

---

## Quickstart

```bash
python start.py          # app and website together, sample factory, date fixed at 14 January 2027
python start.py --real   # your own records, today's date
```

The first run installs what is missing. By hand, step by step:

Requirements: Python 3.14 (the Docker image uses 3.14.5) and Node 22.

```bash
# backend
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
uvicorn backend.app.main:app --host 127.0.0.1 --port 8000   # reads .env from the repo root if there is one
```

Open http://127.0.0.1:8000 and press **Open demo business** (this needs the built frontend, next step). The demo is seeded on
first start and the database is created at `data/ripple.db`.

```bash
# frontend: either build once and let the backend serve it ...
cd frontend && npm ci && npm run build
# ... or run the dev server with hot reload (http://localhost:5173, proxies /api to :8000)
npm run dev
```

```bash
# Docker
docker build -t ripple .
docker run -p 8000:8000 -v ripple-data:/data -e TRUST_PROXY=0 ripple
```

On startup the app loads `.env` from the repo root if it exists (copy `.env.example`). Real environment variables always win over
the file, which is also how a platform like Railway sets them; `RIPPLE_ENV_FILE` points at another file, or empty to load none. The
Docker image does not contain `.env` (see `.dockerignore`): pass variables with `docker run -e` or `--env-file`. Without
`GROQ_API_KEY`, Ask Ripple answers from templates and Setup accepts only reviewed facts.

**Proxy settings matter.** Rate limits and the Bolna webhook allowlist use the client address, and cookies use the request
scheme. The app is the only place `X-Forwarded-For` and `X-Forwarded-Proto` are read (the Docker image starts uvicorn with
`--no-proxy-headers`), and it believes them only when `TRUST_PROXY=1`. With no proxy in front, set `TRUST_PROXY=0` (the
`docker run` above does). Behind Railway or Render, use `TRUST_PROXY=1` and `TRUSTED_PROXY_HOPS=1`; if you are unsure how many
proxies sit in front, set `RIPPLE_DEBUG_IP=1` temporarily and open `/api/debug/ip` to see the client address the app picks, then
unset it.

**The shared demo accounts** (`owner@`, `accountant@`, `supervisor@ripple.demo`) have no built-in password. They accept a password
only when `DEMO_PASSWORD` is set; leave it unset on a public deployment, where visitors use **Open demo business** (a private copy).
The shared business is protected from bulk or destructive changes and is restored to its seeded state when its records change
(`SHARED_DEMO_RESEED_HOURS`, default 24, 0 = off).

### Environment variables

Live variables only; see [.env.example](.env.example).

| Variable | Default | Purpose |
| --- | --- | --- |
| `DATABASE_URL` | `data/ripple.db` | SQLite file (`/data/ripple.db` in the Docker image) |
| `DEMO_PASSWORD` | none | Password of the three shared demo accounts. Unset or empty: they cannot sign in with a password ("Open demo business" still works) |
| `SHARED_DEMO_RESEED_HOURS` | `24` | How often the shared demo is restored if its records changed; `0` = off |
| `GROQ_API_KEY` | none | Enables intake reading and AI Ask Ripple. Optional |
| `GROQ_MODEL`, `ASSISTANT_MODEL`, `ASSISTANT_PROVIDER`, `SNAPSHOT_EXTRACTOR` | `openai/gpt-oss-20b` (intake), `openai/gpt-oss-120b` (Ask Ripple), `groq`, `groq` | Models and providers (`ASSISTANT_PROVIDER=none` forces templates). Ask Ripple uses `ASSISTANT_MODEL`, then `GROQ_MODEL`, then its default |
| `TRUST_PROXY`, `TRUSTED_PROXY_HOPS` | `1`, `1` | Whether `X-Forwarded-For` / `-Proto` are believed, and how many proxies are in front. `TRUST_PROXY=0` when there is no proxy |
| `RIPPLE_DEBUG_IP` | unset | `1` serves `GET /api/debug/ip` (what the app sees of the client address). Temporary; leave unset |
| `COOKIE_SECURE` | `auto` | `auto`, `true` or `false` |
| `ALLOWED_ORIGINS` | empty | Only if the frontend is on another origin |
| `PUBLIC_BASE_URL` | empty | The public URL. Without it, link previews on WhatsApp and LinkedIn show no image; also used for the sitemap and Ripple Voice's webhook URL |
| `RIPPLE_ENV` | unset | `production` makes the app treat itself as deployed (it also detects Railway, Render, Fly and Docker) |
| `RISK_SAMPLES`, `RISK_DRIVER_SAMPLES` | `200`, `30` | Monte Carlo sample counts. A fix uses the same count and the same draws as today's forecast |
| `RISK_PROCESSES`, `RISK_WORKERS` | `1`, `1` | Risk worker processes (0 = in the API process) and threads |
| `MAX_SANDBOXES` | `400` | Cap on live demo copies |
| `RIPPLE_TODAY` | real date | Pin "today" (the screenshots use `2026-10-14`) |
| `FRONTEND_DIST` | `frontend/dist` | Built frontend to serve |
| `SITE_DIST` | none (`/app/site/dist` in the Docker image) | Built website to serve at `/`. Unset: `/` opens the app |
| `BOLNA_API_KEY`, `BOLNA_AGENT_ID`, `BOLNA_WEBHOOK_SECRET`, `BOLNA_AUTH_SCHEME`, `BOLNA_IP_ALLOWLIST`, `DEMO_PHONE_OVERRIDE`, `CALL_WINDOW_START`, `CALL_WINDOW_END` | | Ripple Voice (experimental); demo businesses can only dial `DEMO_PHONE_OVERRIDE` |

## Put it online

One server gives you everything at one address: the website at `/`, the app at `/app` and the API at `/api`. Docker builds all of it. These steps use an
**Azure virtual machine**. No public copy is running yet.

> **Do not use Azure App Service or Static Web Apps.** Ripple keeps its records in a SQLite file, which needs a real disk. App Service storage is a network
> share, and Microsoft [says not to put SQLite on it](https://learn.microsoft.com/en-us/azure/app-service/configure-connect-to-azure-storage).

You need an Azure subscription and the [Azure CLI](https://learn.microsoft.com/en-us/cli/azure/install-azure-cli) on your own computer.

**1. Create the server.** Change `ripple-demo` to a name nobody else in the region has. It becomes the web address.

```bash
az login
az group create --name ripple --location centralindia
az vm create --resource-group ripple --name ripple-vm --image Ubuntu2404 --size Standard_B2s --admin-username azureuser --generate-ssh-keys --public-ip-sku Standard --public-ip-address-dns-name ripple-demo
az vm open-port --resource-group ripple --name ripple-vm --port 80,443
```

If that size is not offered to you, pick another x64 size with 4 GB of memory. Less may not be enough to build the website.

**2. Sign in to it** (same name as above):

```bash
ssh azureuser@ripple-demo.centralindia.cloudapp.azure.com
```

**3. Install Docker and start Ripple.** Run these on the server. Put your own address in the third line.

```bash
curl -fsSL https://get.docker.com | sudo sh
git clone https://github.com/Cshalya30/ripple.git && cd ripple
echo "DOMAIN=ripple-demo.centralindia.cloudapp.azure.com" > .env
sudo docker compose up -d --build
```

The first build takes several minutes. HTTPS is set up by itself.

**4. Check it** at `https://ripple-demo.centralindia.cloudapp.azure.com`:

- `/api/health` says `{"status":"ok"}`
- `/` shows the valley and "One late payment can stop your factory."
- `/app`, then **Open the sample factory**, says "₹1,39,550 short on Monday 18 January, over your bank limit"

"Open the app" on the website opens `/app`.

| To | Run |
| --- | --- |
| Put a new version live (on the server, in `ripple`) | `git pull && sudo docker compose up -d --build` |
| See what went wrong | `sudo docker compose logs --tail 100` |
| Copy the records out | `sudo docker compose stop ripple && sudo docker compose cp ripple:/data/ripple.db . && sudo docker compose start ripple` |
| Pause the server's compute cost (your computer) | `az vm deallocate --resource-group ripple --name ripple-vm` |
| Start it again | `az vm start --resource-group ripple --name ripple-vm` |
| Remove everything, records too | `az group delete --name ripple` |

Azure charges for the server while it runs, and a little for the disk and address when paused. Check the
[price calculator](https://azure.microsoft.com/pricing/calculator/) first.

**Settings** are in [compose.yaml](compose.yaml). It starts as a demo: `RIPPLE_TODAY` keeps the app on 14 January 2027, the day of the website's story.
**Remove that line before a real factory uses Ripple**, or every date will be wrong. Leave `DEMO_PASSWORD` unset; visitors use **Open the sample factory**,
a private copy deleted after 24 hours. Never run `docker compose down -v`: the `-v` deletes the records. Keep one copy running, because rate limits and
half-finished imports live in the memory of one process.

**Before real customers use it:** there is no automatic backup, no password reset by email, and the privacy page and terms have not been checked by a
lawyer. Read [Known issues](docs/KNOWN_ISSUES.md) first.

**Railway instead of Azure:** make a project from this repo, add a volume at `/data`, set the same variables as in `compose.yaml`, and generate a domain.

## Testing

```bash
python -m pip install -r requirements-dev.txt
python -m pytest tests -q                 # backend: 238 passed, 1 skipped (about 9 minutes)
cd frontend && npm ci && npm run build && npm test   # tsc -b type check, then 130 vitest tests
```

The backend suite covers the engine (fixtures and independent arithmetic checks), the API and role redaction, input fuzzing of
every route, Guard, Ask Ripple's provider handling, fix scenarios, CSV import and Ripple Voice with Bolna mocked. Known thin areas:
CSV import and the live Groq extractor. Browser journeys live in `e2e/`:

```bash
cd e2e && npm ci
RIPPLE_URL=http://127.0.0.1:8000 BROWSER_PATH=/path/to/chrome node proof.mjs ./out
```

`BROWSER_PATH` is optional if Playwright's Chromium is installed (`npx playwright-core install chromium`).

**Performance** (`python -m scripts.bench_engine`, Windows 11, Intel i5-1135G7, 32 GB, Python 3.14.5, otherwise idle machine):
one engine run on the 52-event, 90-day demo takes about **10 ms** (10.6 and 9.9 ms in two runs); a full risk refresh with
N = 200 and the per-customer driver runs (M = 30) took about 5 s.

## Project structure

```text
backend/app/        api/ core/ records/ snapshot/ simulation/ services/ intake/ voice/ main.py
frontend/           React app (src/pages, src/engine, src/guard, src/components, src/lib)
tests/              pytest suite (support.py sets the test environment)
e2e/                Playwright scripts (proof.mjs, audit-*.mjs)
fixtures/           simulation fixtures and examples
scripts/            bench_engine.py, gen_docs.py, bolna_setup.py, replay_webhook.py
bolna/              agent prompt and extraction schema for Ripple Voice
docs/               ARCHITECTURE, DATA_MODEL, ENGINE, API, KNOWN_ISSUES, engine/, voice/, assets/
Dockerfile  railway.json  requirements.txt  requirements-dev.txt
```

---

## Status and known limitations

Ripple is at the **pre-pilot** stage. Honestly:

- **No users yet**, and the demo business is synthetic. Nothing here has been validated with a real manufacturer's books.
- **The Tally import has not been tested on a real factory's file.** It was built from published layouts and our own sample files (see `docs/TALLY.md`). It reads an exported file; there is no live connection.
- **One cash-credit or overdraft account per business.** The stock statement layout has not been checked by a CA or against a bank's own form.
- **WhatsApp is not automatic.** Ripple writes the message; a person sends it.
- **Fix terms are illustrative defaults**, now changeable per business in Settings.
- **Risk samples only customer receipts**, and needs at least 20 paid invoices.
- **Ripple Voice is experimental** and has never been run against a live Bolna account.
- **Single node.** SQLite, in-memory state, one worker; there are no real database migrations and no foreign keys.
- **Four languages, not all of the app.** English, Hindi, Kannada and Tamil cover the five main places. Settings, Day by day, risk details, set-up, sign-in and the legal pages are in English. They are machine drafted. The founder accepted the Kannada and Hindi on 22 December 2026; no outside reader has checked any of them.
- **Tax references need a CA's check.** The text now cites Section 37(2)(g) of the Income-tax Act, 2025 (earlier Sec 43B(h) of the 1961 Act), and Guard cites s.269ST and s.40A(3). All are marked `TODO(CA): verify`.

Open issues and bugs: [docs/KNOWN_ISSUES.md](docs/KNOWN_ISSUES.md).

## Team and history

Ripple is built by **Chirantan Shalya** (CEO) and **Parthiv Prashant** (CTO).

It began at the M#2026 hackathon, where team HitNRun built the first version and placed in the Top 10 of 500+ teams. Thanks to
everyone on that team. The hackathon-era repository is preserved: the `hackathon-final` tag and the `archive/hackathon-2026`
branch hold exactly what was there before this cleanup, including the audit reports and patches removed from `main`.

## Contact

- Chirantan Shalya (CEO): <!-- TODO: founder email --> _email to be added_
- Parthiv Prashant (CTO): <!-- TODO: founder email --> _email to be added_

## License

Proprietary. Copyright (c) 2026 Ripple (Chirantan Shalya, Parthiv Prashant). The source is visible for evaluation only; see
[LICENSE](LICENSE).
