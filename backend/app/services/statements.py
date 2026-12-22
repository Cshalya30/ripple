"""The monthly stock statement a business gives its bank, drafted from the records.

One statement per calendar month. A draft starts from the books as they stood at month end (or today, for this month). The CA can change any
figure and any of the bank's margins; the server works the drawing power out again every time, and the books' own figures are kept beside it so
every change made by hand can be seen. Marking it final is what makes the forecast use its drawing power.

TODO(CA): verify the layout and wording against the format each bank asks for.
"""
from __future__ import annotations

import calendar
import json
import re
from datetime import date
from typing import Any

from ..core.db import bump_data_version, insert, now_iso, query, query_one, today, tx
from . import bank

RULES = ("stock_margin_bps", "debtor_margin_bps", "debtor_age_days")
MONTHS_BACK = 24
MONTH = re.compile(r"\d{4}-(0[1-9]|1[0-2])")


class StatementError(ValueError):
    def __init__(self, code: str):
        super().__init__(code)
        self.code = code


def as_of_date(period: str) -> date:
    """Month end, or today while the month is still running."""
    if not MONTH.fullmatch(period):
        raise StatementError("BAD_PERIOD")
    year, month = map(int, period.split("-"))
    if year < 2000:
        raise StatementError("BAD_PERIOD")
    end = date(year, month, calendar.monthrange(year, month)[1])
    now = today()
    if date(year, month, 1) > now or (now.year - year) * 12 + now.month - month > MONTHS_BACK:
        raise StatementError("BAD_PERIOD")
    return min(end, now)


def rules_for(business_id: str) -> dict[str, int]:
    row = bank.account(business_id) or bank.DEFAULTS
    return {key: row[key] for key in RULES}


def _row(business_id: str, period: str) -> dict[str, Any]:
    row = query_one("SELECT * FROM stock_statement WHERE business_id = ? AND period = ?", (business_id, period))
    if row is None:
        raise StatementError("NO_STATEMENT")
    return row


def _power(row: dict[str, Any]) -> dict[str, int]:
    return bank.drawing_power(row["stock_paise"], row["unpaid_suppliers_paise"], row["debtors_paise"], row["stock_margin_bps"], row["debtor_margin_bps"])


def start(business_id: str, period: str) -> dict[str, Any]:
    """A draft from the books. If the month already has a statement, that one is returned unchanged."""
    as_of = as_of_date(period)
    if query_one("SELECT id FROM stock_statement WHERE business_id = ? AND period = ?", (business_id, period)) is None:
        rules = rules_for(business_id)
        books = bank.books_figures(business_id, as_of, rules["debtor_age_days"])
        row = {key: books[key] for key in bank.FIGURES} | rules
        with tx() as conn:
            insert(conn, "stock_statement", {"id": f"{business_id}:st:{period}", "business_id": business_id, "period": period, "as_of": as_of.isoformat(), **row,
                                             "drawing_power_paise": _power(row)["drawing_power_paise"], "books_json": books, "status": "DRAFT"})
    return view(business_id, period)


def reread(business_id: str, period: str) -> dict[str, Any]:
    """Throw away the changes made by hand and start again from the books."""
    row = _row(business_id, period)
    if row["status"] == "FINAL":
        raise StatementError("STATEMENT_FINAL")
    with tx() as conn:
        conn.execute("DELETE FROM stock_statement WHERE id = ? AND business_id = ?", (row["id"], business_id))
    return start(business_id, period)


def change(business_id: str, period: str, body: dict[str, Any]) -> dict[str, Any]:
    row = _row(business_id, period)
    if row["status"] == "FINAL":
        raise StatementError("STATEMENT_FINAL")
    books = json.loads(row["books_json"] or "{}")
    age = body.get("debtor_age_days")
    if age is not None and age != row["debtor_age_days"] and books:
        # A different age limit moves whole bills between "counted" and "too old", so both totals are read again unless they were typed in.
        before, books = books, bank.books_figures(business_id, date.fromisoformat(row["as_of"]), age)
        for key in ("debtors_paise", "debtors_old_paise"):
            if row[key] == before[key]:
                body.setdefault(key, books[key])
    row = row | body
    with tx() as conn:
        conn.execute("UPDATE stock_statement SET stock_paise = ?, unpaid_suppliers_paise = ?, debtors_paise = ?, debtors_old_paise = ?, stock_margin_bps = ?, "
                     "debtor_margin_bps = ?, debtor_age_days = ?, note = ?, drawing_power_paise = ?, books_json = ?, updated_at = ? WHERE id = ? AND business_id = ?",
                     (*(row[k] for k in bank.FIGURES), *(row[k] for k in RULES), row["note"], _power(row)["drawing_power_paise"],
                      json.dumps(books, ensure_ascii=False), now_iso(), row["id"], business_id))
    return view(business_id, period)


def finish(business_id: str, period: str, final: bool) -> dict[str, Any]:
    """Final: the bank has it, so the forecast works from its drawing power. Opening it again puts the forecast back on the one before."""
    row = _row(business_id, period)
    if (row["status"] == "FINAL") != final:
        with tx() as conn:
            conn.execute("UPDATE stock_statement SET status = ?, finalised_at = ?, updated_at = ? WHERE id = ? AND business_id = ?",
                         ("FINAL" if final else "DRAFT", now_iso() if final else None, now_iso(), row["id"], business_id))
            bump_data_version(conn, business_id)
    return view(business_id, period)


def view(business_id: str, period: str) -> dict[str, Any]:
    row = _row(business_id, period)
    books = json.loads(row["books_json"] or "{}")
    before = query_one("SELECT * FROM stock_statement WHERE business_id = ? AND period < ? AND status = 'FINAL' ORDER BY period DESC LIMIT 1", (business_id, period))
    account = bank.status(business_id)
    power = _power(row)
    limit = account["sanctioned_limit_paise"] if account else None
    usable = None if limit is None else min(limit, power["drawing_power_paise"])
    used = account["used_paise"] if account else None
    business = query_one("SELECT name, owner_name, is_sample FROM business WHERE id = ?", (business_id,))
    return {
        "period": period, "as_of": row["as_of"], "status": row["status"], "finalised_at": row["finalised_at"], "note": row["note"],
        "business": {"name": business["name"], "owner_name": business["owner_name"], "is_sample": bool(business["is_sample"])},
        **{key: row[key] for key in (*bank.FIGURES, *RULES)}, **power,
        "limit_paise": limit, "usable_limit_paise": usable, "used_paise": used,
        "room_paise": None if usable is None else usable - used, "above_power_paise": None if used is None else max(0, used - power["drawing_power_paise"]),
        "books": {key: books[key] for key in bank.FIGURES} if books else None,
        "changed": [key for key in bank.FIGURES if books and row[key] != books[key]],
        "unvalued_items": books.get("unvalued_items", []), "lines": books.get("lines", {"stock": [], "suppliers": [], "debtors": [], "debtors_old": []}),
        "before": None if before is None else {"period": before["period"], "drawing_power_paise": before["drawing_power_paise"], **{k: before[k] for k in bank.FIGURES}},
    }


def listing(business_id: str) -> dict[str, Any]:
    now = today()
    months, year, month = [], now.year, now.month
    for _ in range(4):
        months.append(f"{year:04d}-{month:02d}")
        year, month = (year, month - 1) if month > 1 else (year - 1, 12)
    rows = query("SELECT period, as_of, status, drawing_power_paise, finalised_at FROM stock_statement WHERE business_id = ? ORDER BY period DESC LIMIT ?", (business_id, MONTHS_BACK))
    have = {r["period"] for r in rows}
    return {"statements": rows, "can_start": [m for m in months if m not in have], "account": bank.status(business_id)}


# ---------------------------------------------------------------- the CA's clients

def clients(user_id: str) -> list[dict[str, Any]]:
    """Every business that has let this CA in, the ones that need attention first."""
    out = []
    for row in query("SELECT b.id, b.name, b.owner_name, b.is_sample FROM ca_access a JOIN business b ON b.id = a.business_id WHERE a.user_id = ? ORDER BY b.name, b.id", (user_id,)):
        account = bank.status(row["id"])
        latest = query_one("SELECT period, as_of, status, drawing_power_paise FROM stock_statement WHERE business_id = ? ORDER BY period DESC LIMIT 1", (row["id"],))
        out.append({**row, "is_sample": bool(row["is_sample"]), "account": account, "latest": latest})
    order = {"USED_ABOVE_LIMIT": 0, "USED_ABOVE_DRAWING_POWER": 0, "STATEMENT_TOO_OLD": 1, "NO_STATEMENT": 2, "STATEMENT_GETTING_OLD": 3}
    out.sort(key=lambda c: min((order[w] for w in (c["account"]["warnings"] if c["account"] else ["NO_STATEMENT"])), default=9))
    return out


def may_open(user_id: str, business_id: str) -> bool:
    return query_one("SELECT 1 AS yes FROM ca_access WHERE user_id = ? AND business_id = ?", (user_id, business_id)) is not None
