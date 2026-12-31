"""Ready to ask the bank: the next 12 months, the way a bank reads them.

Its own sum, apart from the daily cash forecast. The two share only the records: stock, unpaid bills, the limit and recent sales.
Everything after today comes from four guesses the owner sets (sales growth, days buyers take, days of stock, days suppliers give).

Money tied up in a month = stock + what buyers owe - what suppliers are owed.
Bank money needed = money tied up - the owner's own money in it today. Profit is not counted, so the plan does not flatter.
"""
from __future__ import annotations

from datetime import date, timedelta
from typing import Any

from ..core.db import query_one, today
from . import bank

SALES_DAYS = 90
MONTHS = 12


def start(business_id: str) -> dict[str, Any]:
    """Where the business stands now, and the owner's present habits in days."""
    day = today()
    account = bank.status(business_id)
    books = bank.books_figures(business_id, day, account["debtor_age_days"] if account else bank.DEFAULTS["debtor_age_days"])
    billed = query_one("SELECT COALESCE(SUM(amount_paise), 0) AS total, COUNT(*) AS bills FROM invoice WHERE business_id = ? AND kind = 'RECEIVABLE' AND invoice_date > ? AND invoice_date <= ?",
                       (business_id, (day - timedelta(days=SALES_DAYS)).isoformat(), day.isoformat()))
    stock, owed, owing = books["stock_paise"], books["debtors_paise"] + books["debtors_old_paise"], books["unpaid_suppliers_paise"]
    sales = billed["total"] * 30 // SALES_DAYS
    used = account["used_paise"] if account else 0
    days = lambda amount: round(amount * 30 / sales) if sales else 0  # noqa: E731
    return {
        "as_of": day.isoformat(), "bills": billed["bills"], "sales_month_paise": sales, "stock_paise": stock, "debtors_paise": owed, "suppliers_paise": owing,
        "used_paise": used, "own_paise": stock + owed - owing - used, "limit_paise": account["sanctioned_limit_paise"] if account else None,
        "stock_days": days(stock), "buyer_days": days(owed), "supplier_days": days(owing),
        "statement_as_of": account["statement"]["as_of"] if account else None,
    }


def whole(paise: int) -> int:
    """To the rupee: paise in a guess about next year would only look exact."""
    return (paise + 50) // 100 * 100


def cover(stock: int, owed: int, owing: int, borrowed: int) -> float | None:
    """Stock and money owed to you, for every rupee you owe soon."""
    return round((stock + owed) / (owing + borrowed), 2) if owing + borrowed else None


def plan(business_id: str, growth_pct: int = 0, buyer_days: int | None = None, stock_days: int | None = None, supplier_days: int | None = None) -> dict[str, Any]:
    now = start(business_id)
    if not now["sales_month_paise"]:
        return {"status": "NO_SALES", "now": now}
    own, limit, sales = now["own_paise"], now["limit_paise"], now["sales_month_paise"]
    # A guess left where it is keeps today's exact amount, so month 0 is the books and not a rounding of them.
    guess = {k: now[k] if v is None else v for k, v in {"buyer_days": buyer_days, "stock_days": stock_days, "supplier_days": supplier_days}.items()}
    amount = {"stock_days": now["stock_paise"], "buyer_days": now["debtors_paise"], "supplier_days": now["suppliers_paise"]}
    first = date.fromisoformat(now["as_of"]).replace(day=1)
    months = []
    for i in range(1, MONTHS + 1):
        grown = whole(sales * (1200 + growth_pct * i) // 1200)  # growth spread evenly over the year
        part = {k: whole(amount[k] * grown // sales if guess[k] == now[k] else grown * guess[k] // 30) for k in amount}
        borrowed = max(0, part["stock_days"] + part["buyer_days"] - part["supplier_days"] - own)
        months.append({"month": bank.add_months(first, i).isoformat()[:7], "sales_paise": grown, "stock_paise": part["stock_days"], "debtors_paise": part["buyer_days"],
                       "suppliers_paise": part["supplier_days"], "bank_paise": borrowed, "over_paise": max(0, borrowed - limit) if limit is not None else None})
    top = max(months, key=lambda m: m["bank_paise"])
    last = months[-1]
    return {
        "status": "READY", "now": now, "guess": {"growth_pct": growth_pct, **guess}, "months": months,
        "most": {"month": top["month"], "bank_paise": top["bank_paise"]},
        "first_over": next((m["month"] for m in months if m["over_paise"]), None),
        "more_paise": max(0, top["bank_paise"] - limit) if limit is not None else None,
        "year_sales_paise": sum(m["sales_paise"] for m in months),
        "cover_now": cover(now["stock_paise"], now["debtors_paise"], now["suppliers_paise"], now["used_paise"]),
        "cover_then": cover(last["stock_paise"], last["debtors_paise"], last["suppliers_paise"], last["bank_paise"]),
    }
