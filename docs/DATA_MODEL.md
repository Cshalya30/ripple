# Data model

Ripple stores everything in one SQLite database (`backend/app/core/db.py`, `SCHEMA`). The file is created on first start
(default `data/ripple.db`, or `DATABASE_URL`). WAL mode is on for file databases.

## Units

| Thing | Stored as | Why |
| --- | --- | --- |
| Money | Integer **paise** (`*_paise`). ₹1,25,000 is `12500000`. | Floating point cannot represent most decimal amounts exactly, so sums and comparisons drift. Integer arithmetic is exact and the engine's cash-conservation checks depend on it. |
| Rates | Integer **basis points** (`*_bp`, `*_bps`). 2% is `200`. | Same reason. |
| Quantities | Integer **base units** (`qty`, `qty_delta`). A material has a display `unit` and a `base_unit`; `unit_factor` is how many base units make one display unit. | No fractional stock. Recipes round up per material. |
| Dates | ISO `YYYY-MM-DD` text. Timestamps are ISO text. | Sorts correctly as text. |
| JSON | Text columns ending in `_json`. | Used for small variable blobs (tags, notes, stage history, stored run results). |

Only `src/lib/format.ts` in the frontend turns paise into rupees. Every API field that holds money ends in `_paise`; the
role filter relies on that name to hide money from supervisors (`backend/app/core/auth.py`).

## Relationships

The schema declares **no `FOREIGN KEY` constraints**. Relationships are logical and enforced in application code
(`records/repo.py` checks that a referenced record belongs to the same business before writing). Every table except
`business` carries `business_id`, and every query filters by the business of the signed-in user.

`stock_movement` points at either a material or a product: `item_type` (`MATERIAL` or `PRODUCT`) says which table `item_id`
refers to, so that link is not in the diagram below.

## How records become a forecast

Records (`party`, `invoice`, `txn`, `sales_order`, `purchase_order`, `material`, `product`, `recipe_line`,
`stock_movement`, `recurring_expense`, `scheduled_expense`, `credit_facility`, plus the business settings) are read by
`snapshot/builder.py` into a `BusinessSnapshot`, which the engine runs. `sim_run` stores each run (snapshot, result, hash,
versions); `risk_run` stores each Monte Carlo result. `business.data_version` is bumped by every write and keys the cached
baseline run. See [ENGINE.md](ENGINE.md).

## Notable columns and values

- `user.role`: `OWNER`, `ACCOUNTANT`, `SUPERVISOR`. Supervisors never receive money fields.
- `party.kind`: `CUSTOMER` or `SUPPLIER`. `terms_type`: `ADVANCE`, `ON_DELIVERY` or `CREDIT`. `msme_category`: `MICRO`, `SMALL`, `MEDIUM`.
- `invoice.kind`: `RECEIVABLE` or `PAYABLE`; `status` starts at `OPEN`, and a receivable becomes `PAID` with a `paid_date`. The customer payment-delay history that drives risk is `paid_date - due_date` over paid receivables.
- `txn`: `direction` `IN` or `OUT`; `medium` `UPI`, `NEFT`, `RTGS`, `IMPS`, `CASH` or `CHEQUE`; `status` `CLEARED`, `PENDING` or `BOUNCED`.
- `sales_order.stage`: `PLANNED`, `MATERIALS_READY`, `IN_PRODUCTION`, `READY`, `DELIVERED`; transitions are kept in `stage_history_json`.
- `purchase_order.status`: `ORDERED`, then `PAID`, `ARRIVED` or `CANCELLED`.
- `credit_facility`: one limit with an annual rate in basis points, an optional drawdown fee, an `available_from` date and a `repayment_date`. The engine models a **single drawdown with a bullet repayment and simple interest**. There is no revolving limit, drawing power or overdraft model.
- `voice_call` (experimental): one row per Ripple Voice reminder call, with the outcome and the shortfall before and after.

## Migrations

There is no migration framework. `CREATE TABLE IF NOT EXISTS` never alters a table, so `_migrate()` in `db.py` adds the
columns older database files lack (`sales_order.stage_history_json`, `invoice.disputed`, `invoice.last_called_at`,
`party.do_not_call`). Any other schema change needs a new `ALTER TABLE` there. Tracked in [KNOWN_ISSUES.md](KNOWN_ISSUES.md).

## Schema

Generated from `SCHEMA` by `python -m scripts.gen_docs`.

<!-- BEGIN GENERATED -->
24 tables. Every table except `business` carries `business_id`. `BUSINESS_TABLES` in `backend/app/core/db.py` lists the 17 record tables (everything except `business`, `user` and `session`) that `delete_business_data` clears.

### `business`

| Column | Type | Null | Default | Notes |
| --- | --- | --- | --- | --- |
| `id` | TEXT |  |  | primary key |
| `name` | TEXT |  |  |  |
| `owner_name` | TEXT | yes |  |  |
| `address` | TEXT | yes |  |  |
| `gstin` | TEXT | yes |  |  |
| `udyam_number` | TEXT | yes |  |  |
| `msme_category` | TEXT | yes |  |  |
| `fy_start` | TEXT | yes | `'04-01'` |  |
| `business_type` | TEXT | yes | `'MANUFACTURER'` |  |
| `safety_buffer_paise` | INTEGER |  | `0` | money, integer paise |
| `default_customer_terms_days` | INTEGER |  | `30` |  |
| `default_supplier_terms_days` | INTEGER |  | `30` |  |
| `horizon_days` | INTEGER |  | `90` |  |
| `opening_balance_paise` | INTEGER |  | `0` | money, integer paise |
| `opening_balance_date` | TEXT | yes |  | date (YYYY-MM-DD) |
| `msme_alerts` | INTEGER |  | `1` |  |
| `is_sandbox` | INTEGER |  | `0` |  |
| `data_version` | INTEGER |  | `0` |  |
| `seeded_data_version` | INTEGER | yes |  |  |
| `created_at` | TEXT |  |  | timestamp |
| `updated_at` | TEXT |  |  | timestamp |

### `user`

| Column | Type | Null | Default | Notes |
| --- | --- | --- | --- | --- |
| `id` | TEXT |  |  | primary key |
| `business_id` | TEXT |  |  |  |
| `email` | TEXT |  |  |  |
| `password_hash` | TEXT |  |  |  |
| `name` | TEXT |  |  |  |
| `role` | TEXT |  |  |  |
| `prefs_json` | TEXT |  | `'{}'` | JSON text |
| `created_at` | TEXT |  |  | timestamp |
| `updated_at` | TEXT |  |  | timestamp |

### `session`

| Column | Type | Null | Default | Notes |
| --- | --- | --- | --- | --- |
| `token_hash` | TEXT |  |  | primary key |
| `user_id` | TEXT |  |  | → `user` |
| `business_id` | TEXT |  |  |  |
| `created_at` | TEXT |  |  | timestamp |
| `expires_at` | TEXT |  |  | timestamp |
| `user_agent` | TEXT | yes |  |  |
| `updated_at` | TEXT | yes |  | timestamp |

### `party`

| Column | Type | Null | Default | Notes |
| --- | --- | --- | --- | --- |
| `id` | TEXT |  |  | primary key |
| `business_id` | TEXT |  |  |  |
| `kind` | TEXT |  |  |  |
| `name` | TEXT |  |  |  |
| `city` | TEXT | yes |  |  |
| `description` | TEXT | yes |  |  |
| `phone` | TEXT | yes |  |  |
| `gstin` | TEXT | yes |  |  |
| `udyam_number` | TEXT | yes |  |  |
| `msme_category` | TEXT | yes |  |  |
| `terms_type` | TEXT |  | `'CREDIT'` |  |
| `terms_days` | INTEGER |  | `30` |  |
| `lead_time_days` | INTEGER |  | `0` |  |
| `tags_json` | TEXT |  | `'[]'` | JSON text |
| `notes_json` | TEXT |  | `'[]'` | JSON text |
| `since` | TEXT | yes |  |  |
| `do_not_call` | INTEGER |  | `0` |  |
| `created_at` | TEXT |  |  | timestamp |
| `updated_at` | TEXT |  |  | timestamp |

### `material`

| Column | Type | Null | Default | Notes |
| --- | --- | --- | --- | --- |
| `id` | TEXT |  |  | primary key |
| `business_id` | TEXT |  |  |  |
| `sku` | TEXT |  |  |  |
| `name` | TEXT |  |  |  |
| `unit` | TEXT |  |  |  |
| `base_unit` | TEXT |  |  |  |
| `unit_factor` | INTEGER |  | `1` |  |
| `reorder_safety_days` | INTEGER |  | `7` |  |
| `primary_supplier_id` | TEXT | yes |  | → `party` |
| `avg_cost_paise` | INTEGER |  | `0` | money, integer paise |
| `book_qty` | INTEGER | yes |  |  |
| `book_value_paise` | INTEGER | yes |  | money, integer paise |
| `created_at` | TEXT |  |  | timestamp |
| `updated_at` | TEXT |  |  | timestamp |

### `product`

| Column | Type | Null | Default | Notes |
| --- | --- | --- | --- | --- |
| `id` | TEXT |  |  | primary key |
| `business_id` | TEXT |  |  |  |
| `sku` | TEXT |  |  |  |
| `name` | TEXT |  |  |  |
| `variant_json` | TEXT |  | `'{}'` | JSON text |
| `production_cost_paise` | INTEGER |  | `0` | money, integer paise |
| `production_days` | INTEGER |  | `1` |  |
| `unit_price_paise` | INTEGER |  | `0` | money, integer paise |
| `book_qty` | INTEGER | yes |  |  |
| `book_value_paise` | INTEGER | yes |  | money, integer paise |
| `created_at` | TEXT |  |  | timestamp |
| `updated_at` | TEXT |  |  | timestamp |

### `recipe_line`

| Column | Type | Null | Default | Notes |
| --- | --- | --- | --- | --- |
| `id` | TEXT |  |  | primary key |
| `business_id` | TEXT |  |  |  |
| `product_id` | TEXT |  |  | → `product` |
| `material_id` | TEXT |  |  | → `material` |
| `qty_per_piece` | INTEGER |  |  |  |
| `wastage_bp` | INTEGER |  | `0` | rate, basis points |
| `created_at` | TEXT |  |  | timestamp |
| `updated_at` | TEXT |  |  | timestamp |

### `stock_movement`

| Column | Type | Null | Default | Notes |
| --- | --- | --- | --- | --- |
| `id` | TEXT |  |  | primary key |
| `business_id` | TEXT |  |  |  |
| `item_type` | TEXT |  |  |  |
| `item_id` | TEXT |  |  |  |
| `qty_delta` | INTEGER |  |  |  |
| `reason` | TEXT |  |  |  |
| `ref` | TEXT | yes |  |  |
| `note` | TEXT | yes |  |  |
| `user_id` | TEXT | yes |  | → `user` |
| `date` | TEXT |  |  | date (YYYY-MM-DD) |
| `created_at` | TEXT |  |  | timestamp |
| `updated_at` | TEXT |  |  | timestamp |

### `sales_order`

| Column | Type | Null | Default | Notes |
| --- | --- | --- | --- | --- |
| `id` | TEXT |  |  | primary key |
| `business_id` | TEXT |  |  |  |
| `number` | TEXT |  |  |  |
| `customer_id` | TEXT |  |  | → `party` |
| `product_id` | TEXT | yes |  | → `product` |
| `qty` | INTEGER |  |  |  |
| `unit_price_paise` | INTEGER |  |  | money, integer paise |
| `order_date` | TEXT | yes |  | date (YYYY-MM-DD) |
| `earliest_start_date` | TEXT | yes |  | date (YYYY-MM-DD) |
| `promised_date` | TEXT |  |  | date (YYYY-MM-DD) |
| `priority` | INTEGER |  | `5` |  |
| `stage` | TEXT |  | `'PLANNED'` |  |
| `deposit_paise` | INTEGER |  | `0` | money, integer paise |
| `materials_json` | TEXT | yes |  | JSON text |
| `production_cost_paise` | INTEGER | yes |  | money, integer paise |
| `production_days` | INTEGER | yes |  |  |
| `collection_terms_days` | INTEGER | yes |  |  |
| `stage_history_json` | TEXT |  | `'[]'` | JSON text |
| `created_at` | TEXT |  |  | timestamp |
| `updated_at` | TEXT |  |  | timestamp |

### `purchase_order`

| Column | Type | Null | Default | Notes |
| --- | --- | --- | --- | --- |
| `id` | TEXT |  |  | primary key |
| `business_id` | TEXT |  |  |  |
| `number` | TEXT |  |  |  |
| `supplier_id` | TEXT |  |  | → `party` |
| `material_id` | TEXT | yes |  | → `material` |
| `qty` | INTEGER |  | `0` |  |
| `amount_paise` | INTEGER |  |  | money, integer paise |
| `ordered_date` | TEXT |  |  | date (YYYY-MM-DD) |
| `expected_arrival` | TEXT | yes |  |  |
| `payment_due` | TEXT | yes |  |  |
| `terms_type` | TEXT |  | `'CREDIT'` |  |
| `release_after_invoice_id` | TEXT | yes |  | → `invoice` |
| `status` | TEXT |  | `'ORDERED'` |  |
| `created_at` | TEXT |  |  | timestamp |
| `updated_at` | TEXT |  |  | timestamp |

### `invoice`

| Column | Type | Null | Default | Notes |
| --- | --- | --- | --- | --- |
| `id` | TEXT |  |  | primary key |
| `business_id` | TEXT |  |  |  |
| `kind` | TEXT |  |  |  |
| `party_id` | TEXT |  |  | → `party` |
| `order_id` | TEXT | yes |  | → `sales_order` |
| `number` | TEXT |  |  |  |
| `description` | TEXT | yes |  |  |
| `amount_paise` | INTEGER |  |  | money, integer paise |
| `invoice_date` | TEXT |  |  | date (YYYY-MM-DD) |
| `due_date` | TEXT |  |  | date (YYYY-MM-DD) |
| `promised_date` | TEXT | yes |  | date (YYYY-MM-DD) |
| `status` | TEXT |  | `'OPEN'` |  |
| `paid_date` | TEXT | yes |  | date (YYYY-MM-DD) |
| `disputed` | INTEGER |  | `0` |  |
| `last_called_at` | TEXT | yes |  | timestamp |
| `created_at` | TEXT |  |  | timestamp |
| `updated_at` | TEXT |  |  | timestamp |

### `txn`

| Column | Type | Null | Default | Notes |
| --- | --- | --- | --- | --- |
| `id` | TEXT |  |  | primary key |
| `business_id` | TEXT |  |  |  |
| `party_id` | TEXT | yes |  | → `party` |
| `direction` | TEXT |  |  |  |
| `amount_paise` | INTEGER |  |  | money, integer paise |
| `date` | TEXT |  |  | date (YYYY-MM-DD) |
| `medium` | TEXT |  |  |  |
| `reference` | TEXT | yes |  |  |
| `invoice_id` | TEXT | yes |  | → `invoice` |
| `details` | TEXT | yes |  |  |
| `status` | TEXT |  | `'CLEARED'` |  |
| `receipt_path` | TEXT | yes |  |  |
| `created_at` | TEXT |  |  | timestamp |
| `updated_at` | TEXT |  |  | timestamp |

### `recurring_expense`

| Column | Type | Null | Default | Notes |
| --- | --- | --- | --- | --- |
| `id` | TEXT |  |  | primary key |
| `business_id` | TEXT |  |  |  |
| `label` | TEXT |  |  |  |
| `amount_paise` | INTEGER |  |  | money, integer paise |
| `day_of_month` | INTEGER |  |  |  |
| `active` | INTEGER |  | `1` |  |
| `created_at` | TEXT |  |  | timestamp |
| `updated_at` | TEXT |  |  | timestamp |

### `scheduled_expense`

| Column | Type | Null | Default | Notes |
| --- | --- | --- | --- | --- |
| `id` | TEXT |  |  | primary key |
| `business_id` | TEXT |  |  |  |
| `label` | TEXT |  |  |  |
| `amount_paise` | INTEGER |  |  | money, integer paise |
| `due_date` | TEXT |  |  | date (YYYY-MM-DD) |
| `paid` | INTEGER |  | `0` |  |
| `created_at` | TEXT |  |  | timestamp |
| `updated_at` | TEXT |  |  | timestamp |

### `credit_facility`

| Column | Type | Null | Default | Notes |
| --- | --- | --- | --- | --- |
| `id` | TEXT |  |  | primary key |
| `business_id` | TEXT |  |  |  |
| `label` | TEXT |  |  |  |
| `approved_limit_paise` | INTEGER |  |  | money, integer paise |
| `annual_rate_bps` | INTEGER |  |  |  |
| `drawdown_fee_paise` | INTEGER |  | `0` | money, integer paise |
| `available_from` | TEXT |  |  |  |
| `repayment_date` | TEXT |  |  | date (YYYY-MM-DD) |
| `created_at` | TEXT |  |  | timestamp |
| `updated_at` | TEXT |  |  | timestamp |

### `sim_run`

| Column | Type | Null | Default | Notes |
| --- | --- | --- | --- | --- |
| `id` | TEXT |  |  | primary key |
| `business_id` | TEXT |  |  |  |
| `data_version` | INTEGER |  |  |  |
| `snapshot_hash` | TEXT |  |  |  |
| `scenario_json` | TEXT | yes |  | JSON text |
| `snapshot_json` | TEXT |  |  | JSON text |
| `result_json` | TEXT |  |  | JSON text |
| `meta_json` | TEXT |  |  | JSON text |
| `schema_version` | TEXT |  |  |  |
| `engine_version` | TEXT |  |  |  |
| `kind` | TEXT |  |  |  |
| `duration_ms` | REAL | yes |  |  |
| `created_at` | TEXT |  |  | timestamp |
| `updated_at` | TEXT |  |  | timestamp |

### `risk_run`

| Column | Type | Null | Default | Notes |
| --- | --- | --- | --- | --- |
| `id` | TEXT |  |  | primary key |
| `business_id` | TEXT |  |  |  |
| `snapshot_hash` | TEXT |  |  |  |
| `scenario_hash` | TEXT |  |  |  |
| `seed` | INTEGER |  |  |  |
| `n_samples` | INTEGER |  |  |  |
| `m_samples` | INTEGER |  |  |  |
| `summary_json` | TEXT |  |  | JSON text |
| `duration_ms` | REAL | yes |  |  |
| `created_at` | TEXT |  |  | timestamp |
| `updated_at` | TEXT |  |  | timestamp |

### `assistant_turn`

| Column | Type | Null | Default | Notes |
| --- | --- | --- | --- | --- |
| `id` | TEXT |  |  | primary key |
| `business_id` | TEXT |  |  |  |
| `user_id` | TEXT |  |  | → `user` |
| `message` | TEXT |  |  |  |
| `tool_calls_json` | TEXT |  |  | JSON text |
| `reply` | TEXT |  |  |  |
| `grounding_passed` | INTEGER |  |  |  |
| `mode` | TEXT |  |  |  |
| `created_at` | TEXT |  |  | timestamp |
| `updated_at` | TEXT |  |  | timestamp |

### `guard_review`

| Column | Type | Null | Default | Notes |
| --- | --- | --- | --- | --- |
| `id` | TEXT |  |  | primary key |
| `business_id` | TEXT |  |  |  |
| `flag_key` | TEXT |  |  |  |
| `rule` | TEXT |  |  |  |
| `verdict` | TEXT |  |  |  |
| `note` | TEXT | yes |  |  |
| `user_id` | TEXT | yes |  | → `user` |
| `created_at` | TEXT |  |  | timestamp |
| `updated_at` | TEXT |  |  | timestamp |

### `voice_call`

| Column | Type | Null | Default | Notes |
| --- | --- | --- | --- | --- |
| `id` | TEXT |  |  | primary key |
| `business_id` | TEXT |  |  |  |
| `invoice_id` | TEXT |  |  | → `invoice` |
| `party_id` | TEXT |  |  | → `party` |
| `execution_id` | TEXT | yes |  |  |
| `status` | TEXT |  | `'pending_approval'` |  |
| `outcome` | TEXT | yes |  |  |
| `promised_date` | TEXT | yes |  | date (YYYY-MM-DD) |
| `partial_amount_paise` | INTEGER | yes |  | money, integer paise |
| `partial_date` | TEXT | yes |  | date (YYYY-MM-DD) |
| `transcript` | TEXT | yes |  |  |
| `recording_url` | TEXT | yes |  |  |
| `duration_s` | INTEGER | yes |  |  |
| `cost_paise` | INTEGER | yes |  | money, integer paise |
| `raw_payload_json` | TEXT | yes |  | JSON text |
| `shortfall_before_date` | TEXT | yes |  | date (YYYY-MM-DD) |
| `shortfall_before_paise` | INTEGER | yes |  | money, integer paise |
| `shortfall_after_date` | TEXT | yes |  | date (YYYY-MM-DD) |
| `shortfall_after_paise` | INTEGER | yes |  | money, integer paise |
| `approved_by` | TEXT | yes |  | → `user` |
| `approved_at` | TEXT | yes |  | timestamp |
| `created_at` | TEXT |  |  | timestamp |
| `updated_at` | TEXT |  |  | timestamp |

### `bank_account`

| Column | Type | Null | Default | Notes |
| --- | --- | --- | --- | --- |
| `id` | TEXT |  |  | primary key |
| `business_id` | TEXT |  |  |  |
| `label` | TEXT |  |  |  |
| `kind` | TEXT |  | `'CC'` |  |
| `sanctioned_limit_paise` | INTEGER |  |  | money, integer paise |
| `annual_rate_bps` | INTEGER |  | `0` |  |
| `use_drawing_power` | INTEGER |  | `1` |  |
| `stock_margin_bps` | INTEGER |  | `2500` |  |
| `debtor_margin_bps` | INTEGER |  | `4000` |  |
| `debtor_age_days` | INTEGER |  | `90` |  |
| `statement_max_age_months` | INTEGER |  | `3` |  |
| `created_at` | TEXT |  |  | timestamp |
| `updated_at` | TEXT |  |  | timestamp |

### `stock_statement`

| Column | Type | Null | Default | Notes |
| --- | --- | --- | --- | --- |
| `id` | TEXT |  |  | primary key |
| `business_id` | TEXT |  |  |  |
| `period` | TEXT |  |  |  |
| `as_of` | TEXT |  |  |  |
| `stock_paise` | INTEGER |  |  | money, integer paise |
| `unpaid_suppliers_paise` | INTEGER |  |  | money, integer paise |
| `debtors_paise` | INTEGER |  |  | money, integer paise |
| `debtors_old_paise` | INTEGER |  | `0` | money, integer paise |
| `stock_margin_bps` | INTEGER |  |  |  |
| `debtor_margin_bps` | INTEGER |  |  |  |
| `debtor_age_days` | INTEGER |  |  |  |
| `drawing_power_paise` | INTEGER |  |  | money, integer paise |
| `books_json` | TEXT |  | `'{}'` | JSON text |
| `note` | TEXT | yes |  |  |
| `status` | TEXT |  | `'DRAFT'` |  |
| `finalised_at` | TEXT | yes |  | timestamp |
| `created_at` | TEXT |  |  | timestamp |
| `updated_at` | TEXT |  |  | timestamp |

### `morning_message`

| Column | Type | Null | Default | Notes |
| --- | --- | --- | --- | --- |
| `id` | TEXT |  |  | primary key |
| `business_id` | TEXT |  |  |  |
| `date` | TEXT |  |  | date (YYYY-MM-DD) |
| `texts_json` | TEXT |  |  | JSON text |
| `state` | TEXT |  |  |  |
| `data_version` | INTEGER |  |  |  |
| `ran_at` | TEXT |  |  | timestamp |
| `created_at` | TEXT |  |  | timestamp |
| `updated_at` | TEXT |  |  | timestamp |

### `ca_access`

| Column | Type | Null | Default | Notes |
| --- | --- | --- | --- | --- |
| `id` | TEXT |  |  | primary key |
| `user_id` | TEXT |  |  | → `user` |
| `business_id` | TEXT |  |  |  |
| `created_at` | TEXT |  |  | timestamp |
| `updated_at` | TEXT |  |  | timestamp |

### Indexes

- `ix_statement_b` on `stock_statement`: `stock_statement(business_id, status, as_of)`
- `ix_party_b` on `party`: `party(business_id)`
- `ix_invoice_b` on `invoice`: `invoice(business_id, party_id)`
- `ix_txn_b` on `txn`: `txn(business_id, date)`
- `ix_so_b` on `sales_order`: `sales_order(business_id)`
- `ix_po_b` on `purchase_order`: `purchase_order(business_id)`
- `ix_mv_b` on `stock_movement`: `stock_movement(business_id, item_id)`
- `ix_sim_b` on `sim_run`: `sim_run(business_id, kind, created_at)`
- `ix_risk_b` on `risk_run`: `risk_run(business_id, snapshot_hash, scenario_hash)`
- `ix_session_user` on `session`: `session(user_id)`
- `ix_voice_call_b` on `voice_call`: `voice_call(business_id, invoice_id, created_at)`
- `ix_voice_call_exec` on `voice_call`: `voice_call(execution_id)`

## Full ER diagram (generated)

```mermaid
erDiagram
  business {
    text id PK
    text name
    text owner_name
    text address
    text gstin
    text udyam_number
    text msme_category
    text fy_start
    text business_type
    integer safety_buffer_paise
    integer default_customer_terms_days
    integer default_supplier_terms_days
    integer horizon_days
    integer opening_balance_paise
    text opening_balance_date
    integer msme_alerts
    integer is_sandbox
    integer data_version
    integer seeded_data_version
    text created_at
    text updated_at
  }
  user {
    text id PK
    text business_id
    text email
    text password_hash
    text name
    text role
    text prefs_json
    text created_at
    text updated_at
  }
  session {
    text token_hash PK
    text user_id
    text business_id
    text created_at
    text expires_at
    text user_agent
    text updated_at
  }
  party {
    text id PK
    text business_id
    text kind
    text name
    text city
    text description
    text phone
    text gstin
    text udyam_number
    text msme_category
    text terms_type
    integer terms_days
    integer lead_time_days
    text tags_json
    text notes_json
    text since
    integer do_not_call
    text created_at
    text updated_at
  }
  material {
    text id PK
    text business_id
    text sku
    text name
    text unit
    text base_unit
    integer unit_factor
    integer reorder_safety_days
    text primary_supplier_id
    integer avg_cost_paise
    integer book_qty
    integer book_value_paise
    text created_at
    text updated_at
  }
  product {
    text id PK
    text business_id
    text sku
    text name
    text variant_json
    integer production_cost_paise
    integer production_days
    integer unit_price_paise
    integer book_qty
    integer book_value_paise
    text created_at
    text updated_at
  }
  recipe_line {
    text id PK
    text business_id
    text product_id
    text material_id
    integer qty_per_piece
    integer wastage_bp
    text created_at
    text updated_at
  }
  stock_movement {
    text id PK
    text business_id
    text item_type
    text item_id
    integer qty_delta
    text reason
    text ref
    text note
    text user_id
    text date
    text created_at
    text updated_at
  }
  sales_order {
    text id PK
    text business_id
    text number
    text customer_id
    text product_id
    integer qty
    integer unit_price_paise
    text order_date
    text earliest_start_date
    text promised_date
    integer priority
    text stage
    integer deposit_paise
    text materials_json
    integer production_cost_paise
    integer production_days
    integer collection_terms_days
    text stage_history_json
    text created_at
    text updated_at
  }
  purchase_order {
    text id PK
    text business_id
    text number
    text supplier_id
    text material_id
    integer qty
    integer amount_paise
    text ordered_date
    text expected_arrival
    text payment_due
    text terms_type
    text release_after_invoice_id
    text status
    text created_at
    text updated_at
  }
  invoice {
    text id PK
    text business_id
    text kind
    text party_id
    text order_id
    text number
    text description
    integer amount_paise
    text invoice_date
    text due_date
    text promised_date
    text status
    text paid_date
    integer disputed
    text last_called_at
    text created_at
    text updated_at
  }
  txn {
    text id PK
    text business_id
    text party_id
    text direction
    integer amount_paise
    text date
    text medium
    text reference
    text invoice_id
    text details
    text status
    text receipt_path
    text created_at
    text updated_at
  }
  recurring_expense {
    text id PK
    text business_id
    text label
    integer amount_paise
    integer day_of_month
    integer active
    text created_at
    text updated_at
  }
  scheduled_expense {
    text id PK
    text business_id
    text label
    integer amount_paise
    text due_date
    integer paid
    text created_at
    text updated_at
  }
  credit_facility {
    text id PK
    text business_id
    text label
    integer approved_limit_paise
    integer annual_rate_bps
    integer drawdown_fee_paise
    text available_from
    text repayment_date
    text created_at
    text updated_at
  }
  sim_run {
    text id PK
    text business_id
    integer data_version
    text snapshot_hash
    text scenario_json
    text snapshot_json
    text result_json
    text meta_json
    text schema_version
    text engine_version
    text kind
    real duration_ms
    text created_at
    text updated_at
  }
  risk_run {
    text id PK
    text business_id
    text snapshot_hash
    text scenario_hash
    integer seed
    integer n_samples
    integer m_samples
    text summary_json
    real duration_ms
    text created_at
    text updated_at
  }
  assistant_turn {
    text id PK
    text business_id
    text user_id
    text message
    text tool_calls_json
    text reply
    integer grounding_passed
    text mode
    text created_at
    text updated_at
  }
  guard_review {
    text id PK
    text business_id
    text flag_key
    text rule
    text verdict
    text note
    text user_id
    text created_at
    text updated_at
  }
  voice_call {
    text id PK
    text business_id
    text invoice_id
    text party_id
    text execution_id
    text status
    text outcome
    text promised_date
    integer partial_amount_paise
    text partial_date
    text transcript
    text recording_url
    integer duration_s
    integer cost_paise
    text raw_payload_json
    text shortfall_before_date
    integer shortfall_before_paise
    text shortfall_after_date
    integer shortfall_after_paise
    text approved_by
    text approved_at
    text created_at
    text updated_at
  }
  bank_account {
    text id PK
    text business_id
    text label
    text kind
    integer sanctioned_limit_paise
    integer annual_rate_bps
    integer use_drawing_power
    integer stock_margin_bps
    integer debtor_margin_bps
    integer debtor_age_days
    integer statement_max_age_months
    text created_at
    text updated_at
  }
  stock_statement {
    text id PK
    text business_id
    text period
    text as_of
    integer stock_paise
    integer unpaid_suppliers_paise
    integer debtors_paise
    integer debtors_old_paise
    integer stock_margin_bps
    integer debtor_margin_bps
    integer debtor_age_days
    integer drawing_power_paise
    text books_json
    text note
    text status
    text finalised_at
    text created_at
    text updated_at
  }
  morning_message {
    text id PK
    text business_id
    text date
    text texts_json
    text state
    integer data_version
    text ran_at
    text created_at
    text updated_at
  }
  ca_access {
    text id PK
    text user_id
    text business_id
    text created_at
    text updated_at
  }
  business ||--o{ assistant_turn : "business_id"
  business ||--o{ bank_account : "business_id"
  business ||--o{ ca_access : "business_id"
  business ||--o{ credit_facility : "business_id"
  business ||--o{ guard_review : "business_id"
  business ||--o{ invoice : "business_id"
  business ||--o{ material : "business_id"
  business ||--o{ morning_message : "business_id"
  business ||--o{ party : "business_id"
  business ||--o{ product : "business_id"
  business ||--o{ purchase_order : "business_id"
  business ||--o{ recipe_line : "business_id"
  business ||--o{ recurring_expense : "business_id"
  business ||--o{ risk_run : "business_id"
  business ||--o{ sales_order : "business_id"
  business ||--o{ scheduled_expense : "business_id"
  business ||--o{ session : "business_id"
  business ||--o{ sim_run : "business_id"
  business ||--o{ stock_movement : "business_id"
  business ||--o{ stock_statement : "business_id"
  business ||--o{ txn : "business_id"
  business ||--o{ user : "business_id"
  business ||--o{ voice_call : "business_id"
  invoice ||--o{ purchase_order : "release_after_invoice_id"
  invoice ||--o{ txn : "invoice_id"
  invoice ||--o{ voice_call : "invoice_id"
  material ||--o{ purchase_order : "material_id"
  material ||--o{ recipe_line : "material_id"
  party ||--o{ invoice : "party_id"
  party ||--o{ material : "primary_supplier_id"
  party ||--o{ purchase_order : "supplier_id"
  party ||--o{ sales_order : "customer_id"
  party ||--o{ txn : "party_id"
  party ||--o{ voice_call : "party_id"
  product ||--o{ recipe_line : "product_id"
  product ||--o{ sales_order : "product_id"
  sales_order ||--o{ invoice : "order_id"
  user ||--o{ assistant_turn : "user_id"
  user ||--o{ ca_access : "user_id"
  user ||--o{ guard_review : "user_id"
  user ||--o{ session : "user_id"
  user ||--o{ stock_movement : "user_id"
  user ||--o{ voice_call : "approved_by"
```
<!-- END GENERATED -->
