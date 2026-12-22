"""The bank account a small manufacturer really runs on: a cash credit (CC) or overdraft (OD) limit.

Two rules, both plain arithmetic on integer paise:

* Drawing power = (stock - unpaid suppliers) less the stock margin + debtors within the age limit less the debtor margin.
* Usable limit = the lower of the sanctioned limit and the drawing power.

The bank works from the last stock statement it was given, not from today's books, so the drawing power used by the engine comes
from the latest FINAL statement. Margins, the debtor age limit and the statement's shelf life differ from bank to bank, so they
are settings on the account. With no final statement yet, the sanctioned limit stands and the screens say so.
"""
from __future__ import annotations

import calendar
from datetime import date, timedelta
from typing import Any

from ..core.db import insert, query, query_one, today, tx, update, bump_data_version
from ..snapshot.builder import cleared_paid_by_invoice, on_hand, opening_cash

BPS = 10_000
DEFAULTS = {"stock_margin_bps": 2_500, "debtor_margin_bps": 4_000, "debtor_age_days": 90, "statement_max_age_months": 3}
WARN_DAYS = 15  # start warning this long before the statement gets too old
FIGURES = ("stock_paise", "unpaid_suppliers_paise", "debtors_paise", "debtors_old_paise")


def drawing_power(stock_paise: int, unpaid_suppliers_paise: int, debtors_paise: int, stock_margin_bps: int, debtor_margin_bps: int) -> dict[str, int]:
    """`debtors_paise` is only the part within the age limit. Margins round down, so the result never flatters the business."""
    net_stock = max(0, stock_paise - unpaid_suppliers_paise)
    from_stock = net_stock * (BPS - stock_margin_bps) // BPS
    from_debtors = max(0, debtors_paise) * (BPS - debtor_margin_bps) // BPS
    return {"net_stock_paise": net_stock, "from_stock_paise": from_stock, "from_debtors_paise": from_debtors,
            "drawing_power_paise": from_stock + from_debtors}


def add_months(day: date, months: int) -> date:
    index = day.year * 12 + day.month - 1 + months
    year, month = divmod(index, 12)
    return date(year, month + 1, min(day.day, calendar.monthrange(year, month + 1)[1]))


def account(business_id: str) -> dict[str, Any] | None:
    return query_one("SELECT * FROM bank_account WHERE business_id = ?", (business_id,))


def final_statement(business_id: str) -> dict[str, Any] | None:
    return query_one("SELECT * FROM stock_statement WHERE business_id = ? AND status = 'FINAL' ORDER BY as_of DESC, period DESC LIMIT 1", (business_id,))


def statement_age(statement: dict[str, Any] | None, max_age_months: int, as_of: date) -> dict[str, Any]:
    if statement is None:
        return {"state": "NONE", "as_of": None, "too_old_from": None, "days_left": None}
    limit = add_months(date.fromisoformat(statement["as_of"]), max_age_months)
    left = (limit - as_of).days
    return {"state": "TOO_OLD" if left < 0 else ("GETTING_OLD" if left <= WARN_DAYS else "OK"), "as_of": statement["as_of"],
            "too_old_from": (limit + timedelta(days=1)).isoformat(), "days_left": max(0, left)}


def signed_balance(business_id: str, as_of: date | None = None) -> int:
    """The account's own balance: negative when the limit is in use."""
    business = query_one("SELECT * FROM business WHERE id = ?", (business_id,))
    return opening_cash(business, query("SELECT * FROM txn WHERE business_id = ?", (business_id,)), as_of or today())


def status(business_id: str) -> dict[str, Any] | None:
    """Where the account stands today. `None` when the business has not added a bank limit."""
    row = account(business_id)
    if row is None:
        return None
    statement = final_statement(business_id)
    power = statement["drawing_power_paise"] if statement and row["use_drawing_power"] else None
    usable = row["sanctioned_limit_paise"] if power is None else min(row["sanctioned_limit_paise"], power)
    balance = signed_balance(business_id)
    used = max(0, -balance)
    age = statement_age(statement, row["statement_max_age_months"], today())
    warnings = []
    if power is None and row["use_drawing_power"]:
        warnings.append("NO_STATEMENT")
    if age["state"] in ("TOO_OLD", "GETTING_OLD"):
        warnings.append(f"STATEMENT_{age['state']}")
    if power is not None and used > power:
        warnings.append("USED_ABOVE_DRAWING_POWER")
    if used > row["sanctioned_limit_paise"]:
        warnings.append("USED_ABOVE_LIMIT")
    return {
        "label": row["label"], "kind": row["kind"], "sanctioned_limit_paise": row["sanctioned_limit_paise"],
        "drawing_power_paise": power, "usable_limit_paise": usable, "used_paise": used, "room_paise": usable + balance,
        "annual_rate_bps": row["annual_rate_bps"], "use_drawing_power": bool(row["use_drawing_power"]),
        **{key: row[key] for key in DEFAULTS}, "statement": age, "warnings": warnings,
    }


def save_account(business_id: str, body: dict[str, Any], used_paise: int | None) -> None:
    """Create or change the account. `used_paise` is what the bank shows as used today; the opening balance is set so the books agree with it."""
    existing = account(business_id)
    with tx() as conn:
        if existing is None:
            insert(conn, "bank_account", {"id": f"{business_id}:bank", "business_id": business_id, **DEFAULTS, **body})
        else:
            update(conn, "bank_account", existing["id"], business_id, body)
        if used_paise is not None:
            shift = -used_paise - signed_balance(business_id)
            conn.execute("UPDATE business SET opening_balance_paise = opening_balance_paise + ? WHERE id = ?", (shift, business_id))
        bump_data_version(conn, business_id)


def remove_account(business_id: str) -> bool:
    with tx() as conn:
        count = conn.execute("DELETE FROM bank_account WHERE business_id = ?", (business_id,)).rowcount
        if count:
            bump_data_version(conn, business_id)
    return bool(count)


def books_figures(business_id: str, as_of: date, debtor_age_days: int) -> dict[str, Any]:
    """The four figures of a stock statement, read from the records at a date. Every line behind a total is returned with it."""
    iso = as_of.isoformat()
    stock = on_hand(query("SELECT * FROM stock_movement WHERE business_id = ? ORDER BY date, id", (business_id,)), as_of)
    stock_lines, unvalued = [], []
    for material in query("SELECT * FROM material WHERE business_id = ? ORDER BY name", (business_id,)):
        qty = stock.get(material["id"], 0)
        if qty <= 0:
            continue
        booked = material["book_qty"] == qty and material["book_value_paise"] is not None
        if material["avg_cost_paise"] <= 0 and not booked:
            unvalued.append(material["name"])
        stock_lines.append({"name": material["name"], "qty": qty, "unit": material["unit"], "unit_factor": material["unit_factor"],
                            "value_paise": material["book_value_paise"] if booked else qty * material["avg_cost_paise"] // (material["unit_factor"] or 1)})
    for product in query("SELECT * FROM product WHERE business_id = ? ORDER BY name", (business_id,)):
        qty = stock.get(product["id"], 0)
        if qty > 0 and product["book_qty"] == qty and product["book_value_paise"] is not None:
            stock_lines.append({"name": product["name"], "qty": qty, "unit": "pc", "unit_factor": 1, "value_paise": product["book_value_paise"]})
        elif qty > 0:
            unvalued.append(product["name"])
    paid = cleared_paid_by_invoice(query("SELECT invoice_id, amount_paise, status FROM txn WHERE business_id = ? AND invoice_id IS NOT NULL AND date <= ?", (business_id, iso)))
    names = {p["id"]: p["name"] for p in query("SELECT id, name FROM party WHERE business_id = ?", (business_id,))}
    suppliers, debtors, old = [], [], []
    for inv in query("SELECT * FROM invoice WHERE business_id = ? AND invoice_date <= ? AND (paid_date IS NULL OR paid_date > ?) ORDER BY invoice_date, number", (business_id, iso, iso)):
        left = inv["amount_paise"] - paid.get(inv["id"], 0)
        if left <= 0 or (inv["status"] == "PAID" and not inv["paid_date"]):
            continue
        age = (as_of - date.fromisoformat(inv["invoice_date"])).days
        line = {"name": names.get(inv["party_id"], ""), "number": inv["number"], "invoice_date": inv["invoice_date"], "age_days": age, "amount_paise": left}
        (suppliers if inv["kind"] == "PAYABLE" else debtors if age <= debtor_age_days else old).append(line)
    total = lambda lines, key="amount_paise": sum(line[key] for line in lines)  # noqa: E731
    return {
        "stock_paise": total(stock_lines, "value_paise"), "unpaid_suppliers_paise": total(suppliers), "debtors_paise": total(debtors),
        "debtors_old_paise": total(old), "unvalued_items": unvalued,
        "lines": {"stock": stock_lines, "suppliers": suppliers, "debtors": debtors, "debtors_old": old},
    }
