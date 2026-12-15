# API

The backend mounts three routers (`backend/app/main.py`): auth, application and voice. Every route is under `/api` except
the Bolna webhook (`/webhooks/bolna`) and the health check.

- **Interactive docs:** run the server and open `/docs`. The full OpenAPI 3 description is committed as [openapi.json](openapi.json).
- **Health:** `GET /api/health` and `GET /health` return `{"status": "ok"}`.
- **Auth:** a session cookie set by `POST /api/auth/login` (or the demo sandbox endpoint). Roles are `OWNER`, `ACCOUNTANT` and `SUPERVISOR`. The "Who" column below shows which roles may call each endpoint; `any role` includes supervisors, who receive every response with money fields removed.
- **CSRF:** every write (`POST`, `PUT`, `PATCH`, `DELETE`) under `/api` must send `X-Ripple: 1`, or it is rejected. Bodies over 256 KB are rejected.
- **Errors:** every failure is `{"error": {"code": "SOME_CODE", "details": {...}}}`. Validation failures use `VALIDATION_ERROR` (HTTP 422).
- **Money:** integer paise in fields ending `_paise`. Dates are `YYYY-MM-DD`.
- **Tenancy:** the business comes from the session, never from the request.
- **Rate limits:** logins, demo sandbox creation, AI calls (setup draft, Munim) and `/api/simulation/*` are limited per client address or user. The limiter is in process memory, so production runs one worker.

The tables below are generated from the code by `python -m scripts.gen_docs`.

<!-- BEGIN GENERATED -->
## Auth and demo sandboxes (`api/auth_routes.py`)

| Method | Path | What it does | Who |
| --- | --- | --- | --- |
| POST | `/api/auth/demo` | A private copy of the demo business for this visitor, deleted after 24 hours | public |
| POST | `/api/auth/login` | Sign in with email and password; sets the session cookie | public |
| POST | `/api/auth/logout` | End this session | public |
| POST | `/api/auth/logout-all` | End every session of this user | any role |
| POST | `/api/auth/signup` | Create a business and its owner account | public |
| GET | `/api/me` | The signed-in user, role, business and preferences | any role |
| PUT | `/api/me/prefs` | Save language and display preferences | any role |
| GET | `/api/sessions` | List this user's active sessions | any role |

## Application (`api/app_routes.py`)

| Method | Path | What it does | Who |
| --- | --- | --- | --- |
| GET | `/api/alerts` | Notifications (MSME 45-day clocks, shortfalls) | any role |
| POST | `/api/assistant/chat` | Ask Munim a question; answers only from read-only tools | any role |
| GET | `/api/book/summary` | Position, runway series, fixes and reasons for the Book page | owner, accountant |
| GET | `/api/catalogue` | Products and materials for pickers | any role |
| POST | `/api/data/load-demo` | Replace this business's data with the demo data | owner |
| POST | `/api/data/reset` | Delete this business's records; the business name must be typed as confirmation; refused on the shared demo | owner |
| GET | `/api/engine/day/{day}` | What the engine did on one forecast day | owner, accountant |
| GET | `/api/engine/graph` | Network payload (view=network) or flow payload with server-computed layout (view=flow) | owner, accountant |
| GET | `/api/engine/run` | The current baseline engine run (network and flow payloads) | owner, accountant |
| POST | `/api/engine/scenario` | Run the engine on an edited copy and diff it against baseline | owner, accountant |
| POST | `/api/engine/scenario/chance` | Just the shortfall-chance status of a scenario: cheap to poll while the risk run finishes (no engine run here) | owner, accountant |
| GET | `/api/export` | Download every record of this business as JSON | owner, accountant |
| GET | `/api/export/company/datasheet.csv` | The whole business on one sheet: profile, position, forecast, parties, orders, stock, settings | owner, accountant |
| GET | `/api/export/party/{party_id}/datasheet.csv` | One customer or one supplier: profile, summary, invoices, payments, orders, forecast and notes | owner, accountant |
| GET | `/api/export/transactions.csv` | Download the ledger as CSV | owner, accountant |
| GET | `/api/fixes` | Candidate fixes for the first shortfall, each from a real engine run | owner, accountant |
| POST | `/api/fixes/evaluate` | Evaluate one fix | owner, accountant |
| GET | `/api/guard` | Risk and Finance payload: verdict, simulated futures, flags, checks | owner, accountant |
| POST | `/api/guard/flags/review` | Mark a flagged entry "Looks fine" or "It's real" | owner, accountant |
| POST | `/api/guard/missed` | Report a check Guard did not make (feedback for a rule) | owner, accountant |
| POST | `/api/guard/payment-check` | "If I make this payment": re-run the engine with it | owner, accountant |
| GET | `/api/inventory` | Materials and products with stock and what is short | any role |
| GET | `/api/inventory/summary` | Stock totals | any role |
| POST | `/api/invoices` | Create an invoice (receivable or payable) | owner, accountant |
| PATCH | `/api/invoices/{invoice_id}` | Edit an invoice, mark disputed | owner, accountant |
| POST | `/api/materials` | Create a material | owner, accountant |
| DELETE | `/api/materials/{material_id}` | Delete a material | owner, accountant |
| PATCH | `/api/materials/{material_id}` | Edit a material | owner, accountant |
| POST | `/api/messages/draft` | Draft a reminder in en, ta or hi from a fixed template | owner, accountant |
| POST | `/api/orders/what-if` | "Can I take this order?": add an order and re-run | owner, accountant |
| GET | `/api/parties` | Customers and suppliers with exposure and payment history | owner, accountant |
| POST | `/api/parties` | Create a customer or supplier | owner, accountant |
| GET | `/api/parties/{party_id}` | One party with invoices, payments and notes | owner, accountant |
| PATCH | `/api/parties/{party_id}` | Edit a party | owner, accountant |
| POST | `/api/parties/{party_id}/notes` | Add a note to a party | owner, accountant |
| GET | `/api/purchase-orders` | List purchase orders | any role |
| POST | `/api/purchase-orders` | Create a purchase order | owner, accountant |
| PATCH | `/api/purchase-orders/{po_id}` | Move a purchase order through its stages | any role |
| GET | `/api/recipes/{product_id}` | A product's recipe (bill of materials) | any role |
| PUT | `/api/recipes/{product_id}` | Replace a product's recipe | owner, accountant |
| GET | `/api/risk/forecast` | Monte Carlo risk result for the baseline (status READY, PENDING or INSUFFICIENT_HISTORY) | owner, accountant |
| GET | `/api/sales-orders` | List sales orders | any role |
| POST | `/api/sales-orders` | Create a sales order | owner, accountant |
| PATCH | `/api/sales-orders/{so_id}` | Move a sales order through its stages | any role |
| GET | `/api/settings` | Business profile, money rules, facilities, recurring expenses, team | owner, accountant |
| PUT | `/api/settings/business` | Update the business profile | owner |
| POST | `/api/settings/facilities` | Add a credit facility (single drawdown, bullet repayment) | owner, accountant |
| DELETE | `/api/settings/facilities/{row_id}` | Remove a credit facility | owner, accountant |
| PUT | `/api/settings/money` | Update buffer, default terms, horizon, opening balance | owner, accountant |
| POST | `/api/settings/recurring` | Add a recurring expense | owner, accountant |
| DELETE | `/api/settings/recurring/{row_id}` | Remove a recurring expense | owner, accountant |
| POST | `/api/setup/approve` | Write an approved draft into the records | owner |
| GET | `/api/setup/csv-template` | Download the Ripple CSV template | owner |
| POST | `/api/setup/csv/approve` | Import the previewed CSV | owner |
| POST | `/api/setup/csv/preview` | Parse a CSV and show what would be imported | owner |
| POST | `/api/setup/draft` | Free text to a draft of business facts (Groq), held in memory | owner |
| PATCH | `/api/setup/draft/{draft_id}` | Correct a draft before approval | owner |
| POST | `/api/simulation/compare` | Diff two runs | owner, accountant |
| POST | `/api/simulation/run` | Run the engine on a snapshot you send (rate limited, size checked) | owner, accountant |
| POST | `/api/snapshot/approve` | Same as /api/setup/approve (older name) | owner |
| POST | `/api/snapshot/draft` | Same as /api/setup/draft (older name) | owner |
| GET | `/api/stock-movements` | Stock ledger | any role |
| POST | `/api/stock-movements` | Record a stock movement | any role |
| POST | `/api/team` | Invite a team member | owner |
| DELETE | `/api/team/{user_id}` | Remove a team member | owner |
| GET | `/api/today` | The Today page: headline, cash, to receive, to pay, runway, what to do | owner, accountant |
| GET | `/api/transactions` | Ledger entries | owner, accountant |
| POST | `/api/transactions` | Record a payment or receipt | owner, accountant |
| PATCH | `/api/transactions/{txn_id}` | Edit or clear a ledger entry | owner, accountant |

## Ripple Voice (`api/voice_routes.py`, experimental)

| Method | Path | What it does | Who |
| --- | --- | --- | --- |
| GET | `/api/voice/calls` | List voice calls | owner, accountant |
| POST | `/api/voice/calls` | Place a reminder call after explicit owner approval (needs Bolna; experimental) | owner |
| POST | `/api/voice/calls/preview` | Show the script and any blocking guardrail without calling | owner, accountant |
| GET | `/api/voice/calls/{call_id}` | One call with outcome, promised date and the shortfall before and after | owner, accountant |
| POST | `/webhooks/bolna` | Bolna posts the call result here; guarded by a secret token, not a session | public |
<!-- END GENERATED -->

`POST /webhooks/bolna` is not session-authenticated: Bolna cannot send the CSRF header, so the endpoint requires a secret
`?token=` that matches `BOLNA_WEBHOOK_SECRET` (and, optionally, Bolna's source IPs). See [voice/](voice/).
