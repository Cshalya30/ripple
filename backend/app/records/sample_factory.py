"""The sample factory: the same story the website tells, as real records.

Everything here is made up for the demo and named so that nobody can mistake it for a customer: "Sample factory", "Buyer A",
"Steel supplier". There is no answer in this file. It holds bills, orders, stock and a bank limit; the day the limit breaks and the
three ways out come from the engine.

Dates are offsets from an anchor. The story is told on Thursday 14 January 2027 (`STORY_DAY`); with that anchor the weekdays match
the website.
"""
from __future__ import annotations

import sqlite3
from datetime import date, timedelta

from ..core.db import insert

R = 100
STORY_DAY = date(2027, 1, 14)
NAME = "Sample factory"
LIMIT = 40_00_000
USED_TODAY = 36_66_000

BUYERS = [("a", "Buyer A", 30), ("b", "Buyer B", 45), ("c", "Buyer C", 45), ("d", "Buyer D", 30)]
SUPPLIERS = [("steel", "Steel supplier", "ADVANCE", 0, 1), ("cast", "Castings supplier", "CREDIT", 45, 7), ("parts", "Fasteners supplier", "CREDIT", 30, 4)]
# key, sku, name, unit, base unit, factor, supplier, rupees a unit, units in stock
MATERIALS = [
    ("bar40", "ST-40", "Steel round bar 40 mm", "kg", "g", 1000, "steel", 80, 0),
    ("sheet", "ST-02", "Steel sheet 2 mm", "kg", "g", 1000, "steel", 62, 18_000),
    ("bar25", "ST-25", "Steel round bar 25 mm", "kg", "g", 1000, "steel", 75, 9_200),
    ("cast", "CA-11", "Castings, rough", "pcs", "pcs", 1, "cast", 350, 1_420),
    ("bolt", "FA-08", "Fasteners M8", "pcs", "pcs", 1, "parts", 8, 62_125),
]
# number, buyer, rupees, invoice day, due day, expected day (only when the buyer has given one)
OWED_TO_US = [
    ("INV-0231", "a", 1_45_000, -29, 1, None),
    ("INV-0226", "b", 2_10_000, -39, 6, None),
    ("INV-0228", "c", 2_60_000, -34, 11, None),
    ("INV-0235", "d", 60_000, -15, 15, None),
    ("INV-0238", "b", 9_40_000, -20, 25, None),
    ("INV-0240", "c", 8_85_000, -12, 33, None),
    ("INV-0243", "b", 10_50_000, -6, 39, None),
    ("INV-0245", "c", 9_50_000, -3, 42, None),
    ("INV-0172", "d", 1_20_000, -118, -88, 60),  # older than 90 days, so it does not count for drawing power
]
WE_OWE = [
    ("CS/2214", "cast", 1_45_000, -44, 1),
    ("FS/0871", "parts", 30_000, -23, 7),
    ("FS/0878", "parts", 26_000, -22, 8),
    ("CS/2231", "cast", 40_000, -32, 13),
    ("CS/2246", "cast", 3_10_000, -10, 35),
    ("CS/2250", "cast", 1_69_000, -4, 41),
    ("FS/0899", "parts", 80_000, -5, 25),
]
# paid bills: buyer -> days late, oldest first. Buyer A's middle delay is 12 days.
HISTORY = {"a": [10, 12, 14, 12, 11, 13], "b": [0, 0, -1, 0, 1, 0], "c": [0, -2, 0, 0, 0, 1], "d": [0, 0, 1, 0]}


def seed_sample_factory(conn: sqlite3.Connection, business_id: str, anchor: date, *, is_sandbox: bool = False, name: str = NAME, books: bool = True) -> None:
    """`books=False` leaves out the open bills and the stock: what a Tally export brings."""
    def day(offset: int) -> str:
        return (anchor + timedelta(days=offset)).isoformat()

    def key(kind: str, value: str) -> str:
        return f"{business_id}:{kind}:{value.replace('/', '-')}"

    def add(table: str, prefix: str, value: str, /, **row) -> str:
        row_id = key(prefix, value)
        insert(conn, table, {"id": row_id, "business_id": business_id, **row})
        return row_id

    insert(conn, "business", {
        "id": business_id, "name": name, "owner_name": "Sample owner", "address": None, "msme_category": "SMALL", "safety_buffer_paise": 0,
        "default_customer_terms_days": 45, "default_supplier_terms_days": 45, "horizon_days": 90, "opening_balance_paise": 0,
        "is_sandbox": is_sandbox, "is_sample": 1, "receipt_timing": "HABIT",
    })
    party = {}
    for k, label, terms in BUYERS:
        party[k] = add("party", "p", k, kind="CUSTOMER", name=label, terms_type="CREDIT", terms_days=terms, lead_time_days=0, tags_json=[], notes_json=[], since=day(-420))
    for k, label, terms_type, terms, lead in SUPPLIERS:
        party[k] = add("party", "p", k, kind="SUPPLIER", name=label, terms_type=terms_type, terms_days=terms, lead_time_days=lead, tags_json=[], notes_json=[], since=day(-420))
    material = {}
    for k, sku, label, unit, base, factor, supplier, cost, stock in MATERIALS:
        material[k] = add("material", "m", k, sku=sku, name=label, unit=unit, base_unit=base, unit_factor=factor, reorder_safety_days=7,
                          primary_supplier_id=party[supplier], avg_cost_paise=cost * R)
        if stock and books:
            add("stock_movement", "mv", k, item_type="MATERIAL", item_id=material[k], qty_delta=stock * factor, reason="OPENING", note="Sample stock count", date=day(-14))

    bracket = add("product", "f", "bracket", sku="FG-112", name="Machined bracket", variant_json={}, production_cost_paise=0, production_days=4, unit_price_paise=900 * R)
    add("recipe_line", "r", "bracket", product_id=bracket, material_id=material["bar40"], qty_per_piece=5_000, wastage_bp=0)
    plate = add("product", "f", "plate", sku="FG-118", name="Cover plate", variant_json={}, production_cost_paise=0, production_days=5, unit_price_paise=420 * R)
    add("recipe_line", "r", "plate", product_id=plate, material_id=material["sheet"], qty_per_piece=3_000, wastage_bp=0)
    add("sales_order", "so", "SO-0112", number="SO-0112", customer_id=party["b"], product_id=bracket, qty=800, unit_price_paise=900 * R, order_date=day(-9),
        earliest_start_date=day(0), promised_date=day(9), priority=1, stage="PLANNED", deposit_paise=0, collection_terms_days=60)
    add("sales_order", "so", "SO-0118", number="SO-0118", customer_id=party["c"], product_id=plate, qty=1_500, unit_price_paise=420 * R, order_date=day(-4),
        earliest_start_date=day(18), promised_date=day(29), priority=5, stage="PLANNED", deposit_paise=0, collection_terms_days=45)
    # The steel lot for SO-0112. The supplier sends it the day after the money.
    add("purchase_order", "po", "PO-0457", number="PO-0457", supplier_id=party["steel"], material_id=material["bar40"], qty=4_000 * 1000, amount_paise=3_20_000 * R,
        ordered_date=day(-2), payment_due=day(4), terms_type="ADVANCE", status="ORDERED")

    for number, k, amount, invoiced, due, expected in OWED_TO_US if books else []:
        add("invoice", "inv", number, kind="RECEIVABLE", party_id=party[k], number=number, description="Sample bill", amount_paise=amount * R, invoice_date=day(invoiced),
            due_date=day(due), promised_date=None if expected is None else day(expected), status="OPEN")
    for number, k, amount, invoiced, due in WE_OWE if books else []:
        add("invoice", "inv", number, kind="PAYABLE", party_id=party[k], number=number, description="Sample bill", amount_paise=amount * R, invoice_date=day(invoiced),
            due_date=day(due), status="OPEN")

    txns = []
    for k, delays in HISTORY.items():
        terms = next(t for b, _, t in BUYERS if b == k)
        for i, late in enumerate(delays):
            paid_on = -24 - 27 * (len(delays) - 1 - i) - "abcd".index(k)
            number, amount = f"INV-0{100 + 20 * 'abcd'.index(k) + i}", (1_10_000 + 7_000 * i) * R
            inv = add("invoice", "inv", number, kind="RECEIVABLE", party_id=party[k], number=number, description="Sample bill", amount_paise=amount,
                      invoice_date=day(paid_on - late - terms), due_date=day(paid_on - late), status="PAID", paid_date=day(paid_on))
            txns.append({"party_id": party[k], "direction": "IN", "amount_paise": amount, "date": day(paid_on), "medium": "NEFT", "invoice_id": inv, "details": f"{number} paid"})
    for offset, amount, label in [(-2, 62_000, "Wages, weekly"), (-1, 48_000, "Job work"), (0, 36_000, "Transport and power")]:
        txns.append({"party_id": None, "direction": "OUT", "amount_paise": amount * R, "date": day(offset), "medium": "NEFT", "details": label})
    txns.sort(key=lambda row: row["date"])
    net = 0
    for i, row in enumerate(txns):
        net += row["amount_paise"] if row["direction"] == "IN" else -row["amount_paise"]
        add("txn", "t", f"{i:03d}", status="CLEARED", **row)
    add("scheduled_expense", "sx", "transport", label="Transport", amount_paise=4_550 * R, due_date=day(2), paid=0)
    add("scheduled_expense", "sx", "gas", label="Welding gas", amount_paise=4_000 * R, due_date=day(4), paid=0)
    add("recurring_expense", "rx", "rent", label="Rent", amount_paise=45_000 * R, day_of_month=5, active=1)
    add("recurring_expense", "rx", "wages", label="Wages and power", amount_paise=2_60_000 * R, day_of_month=7, active=1)

    add("bank_account", "bank", "cc", label="Cash credit", kind="CC", sanctioned_limit_paise=LIMIT * R, annual_rate_bps=1_100, use_drawing_power=1,
        stock_margin_bps=2_500, debtor_margin_bps=4_000, debtor_age_days=90, statement_max_age_months=3)
    last = anchor.replace(day=1) - timedelta(days=1)
    add("stock_statement", "st", last.strftime("%Y-%m"), period=last.strftime("%Y-%m"), as_of=last.isoformat(), stock_paise=28_00_000 * R,
        unpaid_suppliers_paise=8_00_000 * R, debtors_paise=45_00_000 * R, debtors_old_paise=1_20_000 * R, stock_margin_bps=2_500, debtor_margin_bps=4_000,
        debtor_age_days=90, drawing_power_paise=42_00_000 * R, books_json={}, note="Sample statement", status="FINAL", finalised_at=last.isoformat())
    conn.execute("UPDATE business SET opening_balance_paise = ?, opening_balance_date = ? WHERE id = ?",
                 (-USED_TODAY * R - net, (date.fromisoformat(txns[0]["date"]) - timedelta(days=1)).isoformat(), business_id))


def seed_sample_ca(conn: sqlite3.Connection, prefix: str, user_id: str, anchor: date) -> str:
    """A CA's desk with three made-up clients: one in order, one whose last statement is too old, one using more than its drawing power."""
    firm = f"{prefix}-ca"
    insert(conn, "business", {"id": firm, "name": "Sample CA desk", "owner_name": "Sample CA", "safety_buffer_paise": 0, "default_customer_terms_days": 45,
                              "default_supplier_terms_days": 45, "horizon_days": 90, "opening_balance_paise": 0, "is_sandbox": True, "is_sample": 1, "morning_enabled": 0})
    for i, name in enumerate(["Sample factory", "Sample client 2", "Sample client 3"], 1):
        client = f"{prefix}-c{i}"
        seed_sample_factory(conn, client, anchor, is_sandbox=True, name=name)
        insert(conn, "ca_access", {"id": f"{client}-access", "user_id": user_id, "business_id": client})
        if i == 2:
            old = anchor.replace(day=1)
            for _ in range(4):  # the last day of the month four months back
                old = old.replace(day=1) - timedelta(days=1)
            conn.execute("UPDATE stock_statement SET period = ?, as_of = ? WHERE business_id = ?", (old.strftime("%Y-%m"), old.isoformat(), client))
        if i == 3:  # stock 14 lakh, suppliers 8 lakh: 4.5 lakh from stock and 27 lakh from debtors
            conn.execute("UPDATE stock_statement SET stock_paise = ?, drawing_power_paise = ? WHERE business_id = ?", (14_00_000 * R, 31_50_000 * R, client))
    return firm
