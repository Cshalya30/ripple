"""Regenerate the parts of docs/ that are derived from the code.

    python -m scripts.gen_docs

Writes docs/openapi.json and rewrites the region between `<!-- BEGIN GENERATED -->` and `<!-- END GENERATED -->` in
docs/API.md (endpoint tables) and docs/DATA_MODEL.md (tables, columns, indexes, ER diagram). Everything outside the
markers is hand-written.
"""
from __future__ import annotations

import json
import os
import re
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ["DATABASE_URL"] = ":memory:"
os.environ.setdefault("ASSISTANT_PROVIDER", "none")

from fastapi.routing import APIRoute  # noqa: E402

from backend.app.api import app_routes, auth_routes, voice_routes  # noqa: E402
from backend.app.core import auth, db  # noqa: E402
from backend.app.main import app  # noqa: E402

DOCS = ROOT / "docs"

# `<column>` -> table it points at. Relationships are logical: the schema declares no FOREIGN KEY constraints.
REF_TABLE = {
    "business_id": "business", "user_id": "user", "party_id": "party", "customer_id": "party", "supplier_id": "party",
    "primary_supplier_id": "party", "product_id": "product", "material_id": "material", "invoice_id": "invoice",
    "sales_order_id": "sales_order", "purchase_order_id": "purchase_order", "approved_by": "user", "order_id": "sales_order",
    "release_after_invoice_id": "invoice",
}

PLAIN_AUTH = {auth.FINANCE: "owner, accountant", auth.ANYONE: "any role", auth.OWNER: "owner"}

# One line per operation. Anything not listed falls back to the handler's docstring, then its name.
DESCRIPTIONS = {
    "POST /api/auth/login": "Sign in with email and password; sets the session cookie",
    "POST /api/auth/logout": "End this session",
    "POST /api/auth/logout-all": "End every session of this user",
    "POST /api/auth/signup": "Create a business and its owner account",
    "GET /api/me": "The signed-in user, role, business and preferences",
    "PUT /api/me/prefs": "Save language and display preferences",
    "GET /api/sessions": "List this user's active sessions",
    "GET /api/alerts": "Notifications (MSME 45-day clocks, shortfalls)",
    "POST /api/assistant/chat": "Ask Ripple a question; answers only from read-only tools",
    "GET /api/book/summary": "Position, runway series, fixes and reasons for the Book page",
    "GET /api/catalogue": "Products and materials for pickers",
    "POST /api/data/load-demo": "Replace this business's data with the demo data",
    "POST /api/data/reset": "Delete this business's records; the business name must be typed as confirmation; refused on the shared demo",
    "GET /api/engine/day/{day}": "What the engine did on one forecast day",
    "GET /api/engine/graph": "Network payload (view=network) or flow payload with server-computed layout (view=flow)",
    "GET /api/engine/run": "The current baseline engine run (network and flow payloads)",
    "POST /api/engine/scenario": "Run the engine on an edited copy and diff it against baseline",
    "GET /api/export": "Download every record of this business as JSON",
    "GET /api/export/transactions.csv": "Download the ledger as CSV",
    "GET /api/fixes": "Candidate fixes for the first shortfall, each from a real engine run",
    "POST /api/fixes/evaluate": "Evaluate one fix",
    "GET /api/guard": "Risk and Finance payload: verdict, simulated futures, flags, checks",
    "POST /api/guard/flags/review": "Mark a flagged entry \"Looks fine\" or \"It's real\"",
    "POST /api/guard/missed": "Report a check Guard did not make (feedback for a rule)",
    "POST /api/guard/payment-check": "\"If I make this payment\": re-run the engine with it",
    "GET /api/inventory": "Materials and products with stock and what is short",
    "GET /api/inventory/summary": "Stock totals",
    "POST /api/invoices": "Create an invoice (receivable or payable)",
    "PATCH /api/invoices/{invoice_id}": "Edit an invoice, mark disputed",
    "POST /api/materials": "Create a material",
    "PATCH /api/materials/{material_id}": "Edit a material",
    "DELETE /api/materials/{material_id}": "Delete a material",
    "POST /api/messages/draft": "Draft a reminder in en, ta or hi from a fixed template",
    "POST /api/orders/what-if": "\"Can I take this order?\": add an order and re-run",
    "GET /api/parties": "Customers and suppliers with exposure and payment history",
    "POST /api/parties": "Create a customer or supplier",
    "GET /api/parties/{party_id}": "One party with invoices, payments and notes",
    "PATCH /api/parties/{party_id}": "Edit a party",
    "POST /api/parties/{party_id}/notes": "Add a note to a party",
    "GET /api/purchase-orders": "List purchase orders",
    "POST /api/purchase-orders": "Create a purchase order",
    "PATCH /api/purchase-orders/{po_id}": "Move a purchase order through its stages",
    "GET /api/recipes/{product_id}": "A product's recipe (bill of materials)",
    "PUT /api/recipes/{product_id}": "Replace a product's recipe",
    "GET /api/risk/forecast": "Monte Carlo risk result for the baseline (status READY, PENDING or INSUFFICIENT_HISTORY)",
    "GET /api/sales-orders": "List sales orders",
    "POST /api/sales-orders": "Create a sales order",
    "PATCH /api/sales-orders/{so_id}": "Move a sales order through its stages",
    "GET /api/settings": "Business profile, money rules, facilities, recurring expenses, team",
    "PUT /api/settings/business": "Update the business profile",
    "PUT /api/settings/money": "Update buffer, default terms, horizon, opening balance",
    "POST /api/settings/facilities": "Add a credit facility (single drawdown, bullet repayment)",
    "DELETE /api/settings/facilities/{row_id}": "Remove a credit facility",
    "POST /api/settings/recurring": "Add a recurring expense",
    "DELETE /api/settings/recurring/{row_id}": "Remove a recurring expense",
    "POST /api/setup/draft": "Free text to a draft of business facts (Groq), held in memory",
    "PATCH /api/setup/draft/{draft_id}": "Correct a draft before approval",
    "POST /api/setup/approve": "Write an approved draft into the records",
    "GET /api/setup/csv-template": "Download the Ripple CSV template",
    "POST /api/setup/csv/preview": "Parse a CSV and show what would be imported",
    "POST /api/setup/csv/approve": "Import the previewed CSV",
    "POST /api/simulation/run": "Run the engine on a snapshot you send (rate limited, size checked)",
    "POST /api/simulation/compare": "Diff two runs",
    "POST /api/snapshot/draft": "Same as /api/setup/draft (older name)",
    "POST /api/snapshot/approve": "Same as /api/setup/approve (older name)",
    "GET /api/stock-movements": "Stock ledger",
    "POST /api/stock-movements": "Record a stock movement",
    "POST /api/team": "Invite a team member",
    "DELETE /api/team/{user_id}": "Remove a team member",
    "GET /api/today": "The Today page: headline, cash, to receive, to pay, runway, what to do",
    "GET /api/transactions": "Ledger entries",
    "POST /api/transactions": "Record a payment or receipt",
    "PATCH /api/transactions/{txn_id}": "Edit or clear a ledger entry",
    "GET /api/voice/calls": "List voice calls",
    "POST /api/voice/calls": "Place a reminder call after explicit owner approval (needs Bolna; experimental)",
    "POST /api/voice/calls/preview": "Show the script and any blocking guardrail without calling",
    "GET /api/voice/calls/{call_id}": "One call with outcome, promised date and the shortfall before and after",
    "POST /webhooks/bolna": "Bolna posts the call result here; guarded by a secret token, not a session",
}


def schema() -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    conn.executescript(db.SCHEMA)
    return conn


def column_note(name: str, ctype: str) -> str:
    if name.endswith("_paise"):
        return "money, integer paise"
    if name.endswith("_bp"):
        return "rate, basis points"
    if name.endswith("_json"):
        return "JSON text"
    if name in {"created_at", "updated_at"} or name.endswith("_at"):
        return "timestamp"
    if name.endswith("_date") or name == "date":
        return "date (YYYY-MM-DD)"
    return ""


def data_model() -> str:
    conn = schema()
    tables = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY rowid")]
    out = [f"{len(tables)} tables. Every table except `business` carries `business_id`. `BUSINESS_TABLES` in `backend/app/core/db.py` lists the "
           "17 record tables (everything except `business`, `user` and `session`) that `delete_business_data` clears.", ""]
    er = ["```mermaid", "erDiagram"]
    edges: set[tuple[str, str, str]] = set()
    for t in tables:
        cols = conn.execute(f'PRAGMA table_info("{t}")').fetchall()
        out += [f"### `{t}`", "", "| Column | Type | Null | Default | Notes |", "| --- | --- | --- | --- | --- |"]
        er.append(f"  {t} {{")
        for _cid, name, ctype, notnull, default, pk in cols:
            notes = [n for n in (("primary key" if pk else ""), column_note(name, ctype), (f"→ `{REF_TABLE[name]}`" if name in REF_TABLE and name != "business_id" and not pk else "")) if n]
            out.append(f"| `{name}` | {ctype or ''} | {'' if notnull or pk else 'yes'} | {'' if default is None else '`' + str(default) + '`'} | {'; '.join(notes)} |")
            er.append(f"    {(ctype or 'TEXT').lower()} {name}{' PK' if pk else ''}")
            if name in REF_TABLE and not pk and REF_TABLE[name] != t:
                edges.add((REF_TABLE[name], t, name))
        er.append("  }")
        out.append("")
    for parent, child, col in sorted(edges):
        er.append(f'  {parent} ||--o{{ {child} : "{col}"')
    er.append("```")
    idx = conn.execute("SELECT name, tbl_name, sql FROM sqlite_master WHERE type='index' AND sql IS NOT NULL ORDER BY rowid").fetchall()
    out += ["### Indexes", ""] + [f"- `{n}` on `{t}`: `{re.sub(r'^CREATE INDEX( IF NOT EXISTS)? \S+ ON ', '', s)}`" for n, t, s in idx]
    return "\n".join(out) + "\n\n## Full ER diagram (generated)\n\n" + "\n".join(er) + "\n"


def api_tables() -> str:
    groups: dict[str, list[tuple[str, str, str, str]]] = {}
    # Newer FastAPI wraps included routers in lazy objects, so walk the routers main.py mounts directly.
    mounted = [("/api", auth_routes.router), ("/api", app_routes.router), ("/api", voice_routes.router), ("", voice_routes.webhook_router)]
    for prefix, router in mounted:
        for route in router.routes:
            if not isinstance(route, APIRoute):
                continue
            calls = [d.call for d in route.dependant.dependencies]
            level = next((label for fn, label in PLAIN_AUTH.items() if fn in calls), "")
            if not level:
                level = "signed in" if auth.current in calls else "public"
            fallback = (route.endpoint.__doc__ or route.name.replace("_", " ")).strip().splitlines()[0].rstrip(".")
            module = route.endpoint.__module__.rsplit(".", 1)[-1]
            for method in sorted(route.methods - {"HEAD", "OPTIONS"}):
                groups.setdefault(module, []).append((method, prefix + route.path, DESCRIPTIONS.get(f"{method} {prefix + route.path}", fallback), level))
    titles = {"auth_routes": "Auth and demo sandboxes (`api/auth_routes.py`)", "app_routes": "Application (`api/app_routes.py`)",
              "voice_routes": "Ripple Voice (`api/voice_routes.py`, experimental)"}
    out = []
    for module, rows in groups.items():
        out += [f"## {titles.get(module, module)}", "", "| Method | Path | What it does | Who |", "| --- | --- | --- | --- |"]
        out += [f"| {m} | `{p}` | {s} | {a} |" for m, p, s, a in sorted(rows, key=lambda r: (r[1], r[0]))]
        out.append("")
    return "\n".join(out)


def splice(path: Path, text: str) -> None:
    begin, end = "<!-- BEGIN GENERATED -->", "<!-- END GENERATED -->"
    head, rest = path.read_text(encoding="utf-8").split(begin, 1)
    _, tail = rest.split(end, 1)
    path.write_text(f"{head}{begin}\n{text.strip()}\n{end}{tail}", encoding="utf-8")


def main() -> None:
    (DOCS / "openapi.json").write_text(json.dumps(app.openapi(), indent=1, sort_keys=True) + "\n", encoding="utf-8")
    splice(DOCS / "API.md", api_tables())
    splice(DOCS / "DATA_MODEL.md", data_model())
    print("wrote docs/openapi.json and refreshed the generated regions of docs/API.md and docs/DATA_MODEL.md")


if __name__ == "__main__":
    main()
