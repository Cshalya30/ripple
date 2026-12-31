<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/readme/logo-dark.svg">
  <img src="docs/assets/readme/logo-light.svg" alt="Ripple" width="260">
</picture>

### See the day your bank limit breaks, and three ways out.

Ripple reads the records a factory already keeps, follows one late payment through steel, orders and the bank,<br>and tells the owner whom to call, how much to arrange, or what to hold.

[![CI](https://github.com/Cshalya30/ripple/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Cshalya30/ripple/actions/workflows/ci.yml?query=branch%3Amain)
![Python 3.14](https://img.shields.io/badge/python-3.14-1f7a4d)
![Node 22](https://img.shields.io/badge/node-22-1f7a4d)
![License: proprietary](https://img.shields.io/badge/license-proprietary-8a8a80)

**[See it](#see-it)** · **[Run it](#run-it-on-a-laptop)** · **[Architecture](#architecture)** · **[Put it online](#put-it-online)** · **[What is not proven yet](#status-and-known-limitations)**

<img src="docs/assets/readme/opening.webp" alt="The website: the camera flies over a valley to a buyer who does not pay, the factory roof lifts to show a machine waiting for steel, the bank limit breaks, and Ripple gives three ways out">

<sub>The website. Sample figures; the valley is an illustration.</sub>

</div>

> [!NOTE]
> **Pre-pilot.** Ripple has no users or customers yet. It works on sample data and is not yet proven with a real factory. Every figure in the pictures is made up.

## The problem

A small factory buys steel, makes parts to order, and runs on a bank limit (cash credit). When one buyer pays late, the trouble travels:

```mermaid
flowchart LR
  A["A buyer pays late"] --> B["Steel cannot<br/>be bought"] --> C["An order slips"] --> D["The bank limit<br/>breaks"]
  D -.->|"less room next month"| B
```

The owner works this out in their head, from Tally and WhatsApp, usually too late to do anything cheap about it.

- **₹8.1 lakh crore** is the estimate of money stuck in late payments to India's micro, small and medium businesses (Economic Survey 2025-26, chapter 8, page 328).
- **73 days** is the average payment cycle for Indian MSMEs in the Recordent 2026 report, against a legal limit of 45 days (Section 15, MSMED Act, 2006). We read it in the press
  ([Media Brief](https://mediabrief.com/recordent-report-highlights-working-capital-stress-for-indian-smes-as-average-overdue-receivables-cross-%E2%82%B93-83-crore/), [Telangana Today](https://telanganatoday.com/indian-msmes-face-mounting-delayed-payments-recordent-report-reveals)), not in the report itself.

## See it

### Today: the problem, then three ways out

<img src="docs/assets/readme/three-ways.webp" alt="Today in the app. First 1,39,550 rupees short on Monday 18 January, then the same screen with Chase, Cash and Hold picked">

One late payment becomes one picture: the buyer, the bank, the steel and the order, joined by wires. Pick a way out and the whole chain is worked out again.

| The sample story | |
| --- | --- |
| Bank limit | ₹40,00,000, with ₹36,66,000 used |
| Buyer A | Owes ₹1,45,000, due 15 January 2027, and usually pays about 12 days late |
| Steel | ₹3,20,000 to pay on Monday 18 January |
| **That day** | **₹1,39,550 over the limit** |
| **Chase** | Get Buyer A to pay by 18 January. ₹5,450 is left |
| **Cash** | Arrange ₹1,39,550 by 18 January. Exactly enough |
| **Hold** | Buy the steel on 20 January. ₹14,450 is left on the lowest day, and order SO-0112 leaves 2 days late |

An answer is called enough only after the engine has run again with it. [`tests/test_sample_factory.py`](tests/test_sample_factory.py) checks these figures, and that the website works them out the same way.

### Light and dark

<table>
<tr>
<td width="50%" valign="top"><img src="docs/assets/readme/today-light.jpg" alt="Today in the light theme"><br><b>Light</b><br>The default</td>
<td width="50%" valign="top"><img src="docs/assets/readme/today-dark.jpg" alt="Today in the dark theme"><br><b>Dark</b><br>Its own colours, one button away</td>
</tr>
</table>

### Every main screen

<table>
<tr>
<td width="50%" valign="top"><img src="docs/assets/readme/money.jpg" alt="Money: buyers and what they owe"><br><b>Money</b><br>Who owes you, whom you owe, and how late each one usually pays</td>
<td width="50%" valign="top"><img src="docs/assets/readme/orders.jpg" alt="Orders on a road of days"><br><b>Orders</b><br>The day you promised, the day it will really leave, and the material it waits for</td>
</tr>
<tr>
<td width="50%" valign="top"><img src="docs/assets/readme/ahead.jpg" alt="The next 90 days"><br><b>Ahead</b><br>Room left under the limit on every day, and the chance of a short one</td>
<td width="50%" valign="top"><img src="docs/assets/readme/risk.jpg" alt="What could go wrong"><br><b>What could go wrong</b><br>200 simulated futures, what is safe to spend, and checks on the books</td>
</tr>
<tr>
<td width="50%" valign="top"><img src="docs/assets/readme/chain.jpg" alt="The Ripple chain"><br><b>Ripple chain</b><br>Suppliers, factory and buyers, with the blocked payment in red</td>
<td width="50%" valign="top"><img src="docs/assets/readme/bank.jpg" alt="The bank limit day by day"><br><b>Bank limit</b><br>How much is used, drawing power, and the day the limit breaks</td>
</tr>
<tr>
<td width="50%" valign="top"><img src="docs/assets/readme/ask-the-bank.jpg" alt="Ready to ask the bank"><br><b>Ready to ask the bank</b><br>The next 12 months the way a bank reads them, as a two-page PDF. No bank has checked it</td>
<td width="50%" valign="top"><img src="docs/assets/readme/statement.jpg" alt="The monthly stock statement"><br><b>Stock statement</b><br>Drafted from your records, marked "Draft for CA review", in Excel or PDF</td>
</tr>
<tr>
<td width="50%" valign="top"><img src="docs/assets/readme/records.jpg" alt="Reading a Tally export"><br><b>Bring your records</b><br>Every column of your file, wired to what Ripple keeps. Nothing is saved until you say so</td>
<td width="50%" valign="top"><img src="docs/assets/readme/stock.jpg" alt="Stock and materials"><br><b>Stock</b><br>What is on the racks, what is free and what runs out</td>
</tr>
</table>

### On a phone

<img src="docs/assets/readme/phone.webp" alt="Six phone screens: Today, Chase picked, Money, Orders, Bank and Ask Ripple">

### The website

<table>
<tr>
<td width="50%" valign="top"><img src="docs/assets/readme/site-guess.jpg" alt="Guess what one late payment does"><br><b>Guess first</b><br>Visitors drag a dot to guess the damage, then see the answer</td>
<td width="50%" valign="top"><img src="docs/assets/readme/site-records.jpg" alt="Bring your records as they are"><br><b>Your records</b><br>Join the one column Ripple does not know</td>
</tr>
<tr>
<td width="50%" valign="top"><img src="docs/assets/readme/site-message.jpg" alt="One message at 6:58 AM"><br><b>One message at 6:58 AM</b><br>In English, Kannada or Hindi. A person presses send</td>
<td width="50%" valign="top"><img src="docs/assets/readme/site-bank.jpg" alt="Ready to ask the bank"><br><b>Move the guesses</b><br>Sales, payment days and stock days change the 12 months</td>
</tr>
</table>

## What Ripple does

39 features, each two taps or fewer from Today. The full list with addresses is in [FEATURE_MAP.md](FEATURE_MAP.md).

| | What you can do |
| --- | --- |
| **See it coming** | The short day and why. The next 90 days. The chain. Day by day, with every decision explained. Risk from 200 futures. Safe to spend. Compare two plans |
| **Act on it** | Chase, Cash or Hold. Do today. The morning message. More fixes with their cost. Test an order or a payment before you say yes. Remind a buyer in four languages |
| **Your records** | Read a Tally export (Excel or XML) or a CSV sheet. Buyers, suppliers, orders, purchases, stock, recipes, payments. Checks for bills paid twice or too much |
| **The bank** | Bank limit and drawing power. Ready to ask the bank. Stock statement |
| **Help and settings** | Ask Ripple by typing or speaking. Search. Alerts. Languages. People and roles. Colours and text size |

**Being built:** calling a buyer, adding entries by speaking, reading PDF bills and other billing software.<br>
**Not built:** a live Tally connection, sending WhatsApp messages by itself ([what it needs](docs/WHATSAPP_API.md)), choosing which order to push first, a CMA draft.

---

## Run it on a laptop

You need Python 3.14 and Node 22. The first run installs the rest.

```bash
git clone https://github.com/Cshalya30/ripple.git && cd ripple
python start.py          # website and app, sample factory, date fixed at 14 January 2027
```

| Command | What it does |
| --- | --- |
| `python start.py` | The demo. Website and app open in the browser |
| `python start.py --real` | Your own records and today's date, in a separate file |
| `python start.py --check` | Starts both, checks that they answer, and stops |

Showing it to somebody? [START_HERE.md](START_HERE.md) has a 3-minute script.

<details>
<summary><b>By hand, step by step, or with Docker</b></summary>

```bash
# server
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

```bash
# app: build it once and the server serves it at http://127.0.0.1:8000
cd frontend && npm ci && npm run build
# or, with hot reload, at http://localhost:5173
npm run dev
```

```bash
# Docker: website, app and server together
docker build -t ripple .
docker run -p 8000:8000 -v ripple-data:/data -e TRUST_PROXY=0 ripple
```

The database is created at `data/ripple.db` on the first start.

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
only when `DEMO_PASSWORD` is set; leave it unset on a public deployment, where visitors use **Open the sample factory** (a private copy).
The shared business is protected from bulk or destructive changes and is restored to its seeded state when its records change
(`SHARED_DEMO_RESEED_HOURS`, default 24, 0 = off).

</details>

---

## Architecture

One server process holds everything: the website, the app, the API and the forecast. Records live in one SQLite file.

```mermaid
flowchart TB
  subgraph BR["Browser"]
    W["Website /<br/>Astro · GSAP"]
    S["App /app<br/>React · TypeScript"]
  end
  subgraph FA["FastAPI, one process"]
    MW["Checks on every request<br/>session · role · CSRF header · size limit"]
    API["API routes /api<br/>sign-in · app · bank · morning · CA · Tally · voice"]
    SV["services<br/>forecast runs · fixes · bank · statements · messages · Ask Ripple"]
    SN["snapshot<br/>records become events"]
    EN["simulation<br/>day-by-day engine"]
    RK["risk worker<br/>200 futures"]
    RE["records<br/>every write goes through here"]
  end
  DB[("SQLite<br/>24 tables")]
  GQ["Groq<br/>optional"]
  BO["Bolna calls<br/>experimental"]

  W -->|"Open the app"| S
  S -->|"JSON + session cookie"| MW --> API
  API --> SV
  API --> RE
  SV --> SN --> EN
  SV --> RK --> EN
  SN --> RE --> DB
  SV -.-> GQ
  API -.-> BO
```

**One rule: every amount and date on screen comes from the engine or the records.** The browser never works out money, and Ask Ripple may not say a number it did not get from a tool.

### From records to an answer

```mermaid
flowchart TB
  T["Tally export, CSV sheet<br/>or typed in"] --> P["Preview<br/>you check what was read"] --> R["Records"]
  R --> S["Snapshot<br/>events, and what each one waits for"]
  S --> G["Engine plays each day forward"]
  G --> D["The short day, and why"]
  G --> M["Risk<br/>200 futures"]
  D --> C["Chase"] & H["Cash"] & O["Hold"]
  C & H & O --> X["Engine runs again<br/>with only that change"]
  X --> Y["Enough, or not enough"]
```

### What happens when the owner opens Today

```mermaid
sequenceDiagram
  participant B as Browser
  participant A as FastAPI
  participant C as Saved runs
  participant E as Engine
  participant D as SQLite
  B->>A: GET /api/today
  A->>D: who is this, which business, which role
  A->>C: forecast for this version of the records?
  alt already worked out
    C-->>A: saved run
  else records have changed
    C->>E: build the snapshot and simulate
    E->>D: read records
    E-->>C: result and a log of every decision
    C-->>A: new run
  end
  A-->>B: the short day, the ways out, the to-do list
  Note over A,B: A supervisor's answer has every rupee amount removed
```

### Online

```mermaid
flowchart LR
  U["Phone or laptop"] -->|HTTPS| CA
  subgraph VM["Azure virtual machine, Docker Compose"]
    CA["Caddy<br/>gets the certificate"] --> RI["Ripple<br/>website + app + API"]
    RI --> VO[("Disk volume<br/>/data/ripple.db")]
  end
```

### Where things are

```text
backend/app/
  api/          routes: sign-in, app, bank, morning, CA, Tally, voice
  core/         database, sessions, roles, rate limits
  records/      every write to business records, Tally and CSV readers, sample factory
  snapshot/     records become events with dependencies
  simulation/   the day-by-day engine, what-if changes, comparison
  services/     forecast runs, risk, fixes, bank, statements, messages, Ask Ripple
  intake/       set-up in your own words
  voice/        calls to buyers (experimental)
frontend/       the app (React)
site/web/       the website (Astro)
site/3d/        scripts that draw the valley in Blender
tests/  e2e/    server tests, browser checks
docs/           deeper documents, listed below
```

---

## How the forecast works

<details open>
<summary><b>1. Records become a chain of events</b></summary>

Each order is a chain. A supplier who wants money first holds up the steel; one who gives credit does not.

```mermaid
flowchart LR
  P1["Pay supplier"] -->|"+ lead time"| A1["Steel arrives"] --> PS["Start making"] -->|"+ production days"| PC["Finished"] --> DL["Delivered"] -->|"+ buyer's terms<br/>+ usual delay"| CR["Money arrives"]
```

Open bills, expenses and credit are events too. Loops are rejected, and one forecast holds at most 500 events.

</details>

<details>
<summary><b>2. The engine plays each day forward</b></summary>

For each day it runs whatever is possible, in a fixed order: money and goods in, then goods moving, then money out. Within a group, order priority, then event priority, then due date, then the event's id.

An event runs only when its day has come and what it waits for is done. Without a bank limit, cash never goes below zero; a payment that cannot be afforded is **blocked**, with the reason written down, and tried again the next day. The shortfall is worked out afterwards as cash minus payments that fell due and could not be made. How a bank limit changes this is in [docs/ENGINE.md](docs/ENGINE.md).

**Why simple rules and not an optimiser:** an owner can follow why each payment waited, the same records always give the same answer, and one run takes about 10 ms. The price is that the plan is not guaranteed to be the best possible one.

</details>

<details>
<summary><b>3. Risk is a simulation, not AI</b></summary>

For each buyer Ripple takes how late they paid before, and runs the engine 200 times with delays drawn from that history.

- A buyer with `n` paid bills is drawn from their own history with weight `n / (n + 5)`, otherwise from everybody's.
- It gives the chance of a short day within 30, 60 and 90 days, a likely range for each day, and which buyer moves the risk most.
- It needs at least 20 paid bills. With fewer it says so and shows no percentage.
- Only buyers' payments vary. Supplier dates, production and expenses do not.

</details>

<details>
<summary><b>4. Ask Ripple only repeats what the tools say</b></summary>

It answers from **16 read-only tools** and cannot change a record. Every number in an answer must appear in a tool's result from the same turn; if not, the model is asked once to rewrite, and after that Ripple shows a fixed answer built from the same tools. Without a `GROQ_API_KEY` it always uses the fixed answers.

</details>

<details>
<summary><b>5. The terms in the fixes are examples</b></summary>

A 2% early-payment discount, a 90% advance on a bill at 1.5% for 30 days, a 10-day supplier extension and a 30% deposit are starting values, not market terms. Each business can change them in Settings.

</details>

## Data

SQLite, 24 tables. **Money is stored as whole paise** (₹1,25,000 is `12500000`), so no sum is ever rounded by accident. Every query is limited to the signed-in user's business. All tables and columns: [docs/DATA_MODEL.md](docs/DATA_MODEL.md).

```mermaid
erDiagram
  business ||--o{ user : has
  business ||--o{ party : "buys from, sells to"
  business ||--o{ bank_account : "has a limit"
  business ||--o{ stock_statement : drafts
  business ||--o{ morning_message : receives
  business ||--o{ sim_run : "forecast runs"
  user ||--o{ session : opens
  party ||--o{ invoice : "billed or owes"
  party ||--o{ sales_order : places
  party ||--o{ purchase_order : supplies
  sales_order ||--o{ invoice : becomes
  invoice ||--o{ txn : "paid by"
  product ||--o{ recipe_line : needs
  material ||--o{ recipe_line : "used in"
  material ||--o{ purchase_order : bought
```

## Built with

| Part | Choice | Why |
| --- | --- | --- |
| Server | Python 3.14, FastAPI 0.168, Pydantic 2.13 | Typed requests, and fast enough for a 10 ms engine |
| Records | SQLite | One file, nothing to set up. More than one server would need Postgres |
| Engine | Plain Python | Small, always the same answer, easy to check |
| App | React 18, TypeScript 5.6, Vite 5, React Router 7 | |
| App state | TanStack Query 5, Zustand 5 | |
| Drawings and charts | Our own SVG, React Flow 12 for the chain, Motion 15 | Exact control over the wires and the limit line |
| Files | openpyxl, ReportLab, HarfBuzz | Excel and PDF with Kannada, Hindi and Tamil letters joined correctly |
| Website | Astro 7, GSAP 3, Blender for the valley | |
| Language model | Groq, optional | Only for Ask Ripple and set-up in your own words |
| Online | Docker, Caddy | One address, HTTPS by itself |

Type: Google Sans, under the SIL Open Font License.

<details>
<summary><b>API at a glance</b></summary>

Everything is under `/api` except the Bolna webhook. Full tables: [docs/API.md](docs/API.md). OpenAPI: [docs/openapi.json](docs/openapi.json).

| Group | Main endpoints | Who |
| --- | --- | --- |
| Auth | `POST /api/auth/login`, `/auth/demo`, `/auth/signup`, `GET /api/me`, `/sessions` | public / any role |
| Today and Book | `GET /api/today`, `/book/summary`, `/alerts`, `/risk/forecast`, `/fixes` | owner, accountant (alerts: any role) |
| Engine | `GET /api/engine/run`, `/engine/graph`, `/engine/day/{day}`, `POST /engine/scenario`, `/fixes/evaluate`, `/orders/what-if` | owner, accountant |
| Records | `/api/parties`, `/invoices`, `/transactions`, `/sales-orders`, `/purchase-orders`, `/materials`, `/recipes/{id}`, `/stock-movements` | owner, accountant (stock, order stages: any role) |
| Guard | `GET /api/guard`, `POST /guard/payment-check`, `/guard/flags/review` | owner, accountant |
| Bank | `GET /api/bank`, `/bank/ask`, `/statements`, `/statements/{period}/file.{kind}` | owner, accountant |
| Tally export | `POST /api/tally/preview`, `/tally/apply` | owner, accountant |
| Morning message | `GET /api/morning`, `POST /morning/run` | owner, accountant |
| Setup | `POST /api/setup/draft`, `/setup/approve`, `/setup/csv/preview`, `/setup/csv/approve` | owner |
| Ask Ripple | `POST /api/assistant/chat` | any role |
| Engine as a pure function | `POST /api/simulation/run`, `/simulation/compare` | owner, accountant |
| Voice (experimental) | `/api/voice/calls`, `POST /webhooks/bolna` | owner, accountant; webhook by secret token |

</details>

## Security and privacy

| Who | Sees |
| --- | --- |
| **Owner** | Everything |
| **Accountant** | The same figures. Only the owner can change the business settings or the team, reset the data or set up a new business |
| **Supervisor** | Orders and stock. **No rupee amounts:** the server removes them before the answer is sent |

- There is **no bank connection**. Ripple keeps only what is typed in or imported.
- Changes need an extra header (against forged requests), requests are limited in size, and sign-in and heavy routes are rate limited.
- "Open the sample factory" makes a private copy, deleted after 24 hours.
- Ripple claims no certification. To report a weakness: [SECURITY.md](SECURITY.md).

---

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

Until the branch `finish/v5` is merged into `main`, clone that branch instead: `git clone -b finish/v5 https://github.com/Cshalya30/ripple.git && cd ripple`.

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

<details>
<summary><b>All settings (environment variables)</b></summary>

See [.env.example](.env.example).

| Variable | Default | Purpose |
| --- | --- | --- |
| `DATABASE_URL` | `data/ripple.db` | SQLite file (`/data/ripple.db` in the Docker image) |
| `DEMO_PASSWORD` | none | Password of the three shared demo accounts. Unset or empty: they cannot sign in with a password ("Open the sample factory" still works) |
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
| `RIPPLE_TODAY` | real date | Pin "today" (the demo and these pictures use `2027-01-14`) |
| `FRONTEND_DIST` | `frontend/dist` | Built frontend to serve |
| `SITE_DIST` | none (`/app/site/dist` in the Docker image) | Built website to serve at `/`. Unset: `/` opens the app |
| `BOLNA_API_KEY`, `BOLNA_AGENT_ID`, `BOLNA_WEBHOOK_SECRET`, `BOLNA_AUTH_SCHEME`, `BOLNA_IP_ALLOWLIST`, `DEMO_PHONE_OVERRIDE`, `CALL_WINDOW_START`, `CALL_WINDOW_END` | | Ripple Voice (experimental); demo businesses can only dial `DEMO_PHONE_OVERRIDE` |

</details>

---

## Testing

Last full round: 31 December 2026, on Windows 11.

| Check | Result |
| --- | --- |
| Server tests (`python -m pytest tests -q`) | 403 passed, 1 skipped |
| App tests (`npm test`) and type check | 130 passed, no type errors |
| Whole journey, website and app together, four screen sizes (`e2e/proof.mjs`) | 132 of 132 |
| Accessibility scan (axe, `e2e/audit-a11y.mjs`) | 114 scans, 0 problems |
| Keyboard only (`e2e/audit-keyboard.mjs`) | 521 stops, 0 problems |
| Website on an imitated slow phone | Home 1.3 s; the Everything page 3.7 s, over our 2.5 s target |
| Not done yet | Docker on our own machines, a real phone, Safari, Firefox, the app's speed since the redesign |

<details>
<summary><b>Run them yourself</b></summary>

```bash
python -m pip install -r requirements-dev.txt
python -m pytest tests -q
cd frontend && npm ci && npm run build && npm test
```

```bash
# with the website and app running at one address, as in the Docker image
cd e2e && npm ci
RIPPLE_URL=http://127.0.0.1:8000 SITE_URL=http://127.0.0.1:8000 node proof.mjs ./out
```

If Chrome is not found, set `BROWSER_PATH`, or run `npx playwright-core install chromium`.

Engine speed: `python -m scripts.bench_engine`. One run of a 52-event, 90-day business takes about 10 ms on an Intel i5-1135G7. A full risk refresh takes about 5 s.

</details>

## Status and known limitations

- **No real factory yet.** Nothing here has been checked against a real manufacturer's books, and the Tally reader has only seen files we made from published layouts.
- **Not checked by a professional.** No CA or bank has checked the stock statement or the bank plan, no CA has checked the tax references, and no lawyer has checked the privacy page and terms.
- **WhatsApp is not automatic.** Ripple writes the message and a person sends it.
- **Languages are drafts.** Kannada, Hindi and Tamil cover the main screens. No outside reader has checked them, and some screens are English only.
- **One bank limit per business.**
- **Calling a buyer** has never run against a live Bolna account.
- **One server only.** There is no automatic backup and no password reset by email.

Open issues: [docs/KNOWN_ISSUES.md](docs/KNOWN_ISSUES.md).

## Documents

| Read | For |
| --- | --- |
| [START_HERE.md](START_HERE.md) | Running it and showing it in 3 minutes |
| [FEATURE_MAP.md](FEATURE_MAP.md) | Every feature and where it opens |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | The server and app in detail |
| [docs/ENGINE.md](docs/ENGINE.md) | The forecast rules, the bank limit and risk |
| [docs/DATA_MODEL.md](docs/DATA_MODEL.md) · [docs/API.md](docs/API.md) | Tables and routes |
| [docs/TALLY.md](docs/TALLY.md) | What is read from a Tally export |
| [DECISIONS.md](DECISIONS.md) | What we chose and why |
| [CONTRIBUTING.md](CONTRIBUTING.md) · [CHANGELOG.md](CHANGELOG.md) | Working on it, and what changed |

## Team

Ripple is built by **Chirantan Shalya** (CEO) and **Parthiv Prashant** (CTO).

It began at the M#2026 hackathon, where team HitNRun built the first version and placed in the Top 10 of 500+ teams. Thanks to
everyone on that team. The hackathon-era repository is preserved: the `hackathon-final` tag and the `archive/hackathon-2026`
branch hold exactly what was there before this cleanup, including the audit reports and patches removed from `main`.

## License

Proprietary. Copyright (c) 2026 Ripple (Chirantan Shalya, Parthiv Prashant). The source is visible for evaluation only; see [LICENSE](LICENSE).
