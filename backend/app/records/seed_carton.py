"""Tunga Box & Board: the corrugated box demo business (DEMO_SEED=carton).

A fictional 3-ply/5-ply box unit in Peenya 2nd Stage, Bengaluru: one corrugator line, about 35 workers, about
₹6 crore a year in sales. Every name here is made up: no party is a real firm.

The story Today tells: an FMCG distributor's invoice is overdue and promised late, so the kraft mill's bill falls due
before that money arrives. The mill holds the next lot of 150 GSM reels until its bill is paid, a 5-ply order waits
for those reels, and the cash credit runs out on the day the bill is due.

Bank: a cash credit (CC) limit of ₹1,50,00,000, about 83% used. The bank figure seeded here is the room left on the
CC (limit minus used), which is the money the unit can actually spend. PROMPT 05 models the limit and drawing power.

Every date is an offset from the anchor day, so the story reads the same on any day. All amounts are integer paise.
The payment-delay history is synthetic and is labelled as such in the product.
"""
from __future__ import annotations

import random
import sqlite3
from datetime import date, timedelta

from ..core.db import insert

R = 100  # paise per rupee
KG = 1000  # grams per kg; reels and consumables are counted in grams

NAME = "Tunga Box & Board"
PEOPLE = {"OWNER": "Suresh Hegde", "ACCOUNTANT": "Kavitha Rao", "SUPERVISOR": "Manjunath K"}

CC_LIMIT = 1_50_00_000
CC_USED = 1_24_50_000  # 83% of the limit
TARGET_CASH = CC_LIMIT - CC_USED  # ₹25,50,000 of room on the CC


def _d(anchor: date, offset: int) -> str:
    return (anchor + timedelta(days=offset)).isoformat()


SUPPLIERS = [
    # key, name, city, description, phone, msme, terms_type, terms_days, lead, tags, since
    ("hemavathi", "Hemavathi Kraft Mill", "Hassan", "Kraft paper mill", "+91 98000 00301", "SMALL", "CREDIT", 60, 3,
     ["Kraft reels 150 GSM BF 18"], "2019-04-01"),
    ("malaprabha", "Malaprabha Paper Mills", "Belagavi", "Kraft paper mill", "+91 98000 00302", "SMALL", "CREDIT", 45, 6,
     ["Kraft reels 120 GSM BF 16"], "2020-08-15"),
    ("sharavathi", "Sharavathi Kraft Papers", "Shivamogga", "Kraft paper mill", "+91 98000 00303", "MICRO", "CREDIT", 60, 7,
     ["Fluting medium 140 GSM BF 18"], "2021-11-01"),
    ("bhadra", "Bhadra Reel Traders", "Bengaluru", "Kraft paper trader", "+91 98000 00304", "MICRO", "ADVANCE", 0, 2,
     ["Kraft reels 180 GSM BF 22", "Odd-deckle reels"], "2022-06-10"),
    ("deccan", "Deccan Starch Products", "Tumakuru", "Corrugating starch and adhesive", "+91 98000 00305", "MICRO", "CREDIT", 30, 1,
     ["Maize starch", "Borax"], "2020-01-20"),
    ("vishwa", "Vishwa Stitching Wire Works", "Bengaluru", "Stitching wire", "+91 98000 00306", "MICRO", "CREDIT", 30, 1,
     ["Stitching wire 2.0 mm"], "2021-03-05"),
    ("colourline", "Colourline Inks", "Bengaluru", "Flexo printing ink", "+91 98000 00307", "MICRO", "CREDIT", 45, 3,
     ["Water-based flexo ink"], "2023-02-01"),
    ("nelamangala", "Nelamangala Roadways", "Bengaluru", "Goods transport", "+91 98000 00308", None, "CREDIT", 15, 0,
     ["Local and Hosur deliveries"], "2021-07-01"),
]

CUSTOMERS = [
    # key, name, city, description, phone, terms_days, tags, since, delay history (days after due)
    ("nisarga", "Nisarga Consumer Distributors", "Bengaluru", "FMCG distributor", "+91 98000 00401", 30,
     ["5-ply shipper boxes"], "2022-02-01", [10, 18, 24, 30, 38, 44, 50, 55, 58, 60]),
    ("arogya", "Arogya Pharma Formulations", "Bommasandra", "Pharma maker", "+91 98000 00402", 30,
     ["Pharma shippers"], "2021-05-01", [4, 9, 6, 12, 5, 8, 3, 10, 7, 9, 6, 4, 8, 11, 5, 7]),
    ("sharada", "Sharada Auto Components", "Hosur", "Auto parts maker", "+91 98000 00403", 60,
     ["5-ply boxes with partitions"], "2022-09-15", [0, 5, 2, 8, 3, 6, 0, 9, 4, 2, 7, 3, 5, 4]),
    ("annapoorna", "Annapoorna Snacks", "Bengaluru", "Packaged snacks maker", "+91 98000 00404", 30,
     ["3-ply cartons"], "2020-10-01", [8, 12, 15, 10, 18, 9, 14, 20, 11, 13, 16, 10, 12, 19, 9, 15, 11, 17, 13, 14]),
    ("sanjeevini", "Sanjeevini Healthcare", "Bengaluru", "Pharma distributor", "+91 98000 00405", 60,
     ["Pharma shippers"], "2023-01-10", [5, 12, 8, 15, 10, 6, 18, 9, 11, 14, 7, 13, 10, 16, 12]),
    ("hasiru", "Hasiru Home Essentials", "Bengaluru", "Online seller", "+91 98000 00406", 45,
     ["Printed mailer boxes"], "2023-08-01", [10, 18, 12, 25, 8, 20, 30, 15, 22, 14, 18, 26]),
    ("uttara", "Uttara Crafts Online", "Mysuru", "Online seller", "+91 98000 00407", 60,
     ["Printed mailer boxes"], "2024-02-15", [15, 28, 20, 35, 25, 40, 18, 30, 24]),
    ("malnad", "Malnad Spice Foods", "Chikkamagaluru", "Food brand", "+91 98000 00408", 75,
     ["5-ply export cartons"], None, []),
]

MATERIALS = [
    # key, sku, name, unit, base_unit, factor, supplier, avg cost per kg (rupees), on hand (grams)
    ("k120", "RM-KRF-120", "Kraft reel 120 GSM BF 16", "kg", "g", KG, "malaprabha", 36, 11_000 * KG),
    ("k150", "RM-KRF-150", "Kraft reel 150 GSM BF 18", "kg", "g", KG, "hemavathi", 40, 2_000 * KG),
    ("k140", "RM-FLT-140", "Fluting medium 140 GSM BF 18", "kg", "g", KG, "sharavathi", 39, 6_000 * KG),
    ("k180", "RM-KRF-180", "Kraft reel 180 GSM BF 22", "kg", "g", KG, "bhadra", 46, 4_000 * KG),
    ("starch", "RM-STR-MZE", "Maize starch, corrugating grade", "kg", "g", KG, "deccan", 34, 1_800 * KG),
    ("wire", "RM-WIR-200", "Stitching wire 2.0 mm", "kg", "g", KG, "vishwa", 95, 300 * KG),
    ("ink", "RM-INK-FLX", "Flexo ink, water-based", "kg", "g", KG, "colourline", 260, 260 * KG),
]

PRODUCTS = [
    # key, sku, name, spec, conversion cost per box, days, price per box, recipe [(material, grams per box, wastage bp)]
    ("b3", "FG-3P-301", "3-ply carton 300×200×150 mm", {"ply": "3", "size": "300×200×150 mm", "paper": "120 GSM BF 16"}, 3, 2, 19,
     [("k120", 330, 600), ("starch", 14, 0), ("ink", 2, 0)]),
    ("b5", "FG-5P-501", "5-ply shipper 450×300×300 mm", {"ply": "5", "size": "450×300×300 mm", "paper": "150 GSM BF 18"}, 7, 3, 58,
     [("k150", 560, 600), ("k140", 300, 600), ("starch", 36, 0), ("wire", 4, 0)]),
    ("ph", "FG-5P-502", "5-ply pharma shipper 400×300×250 mm", {"ply": "5", "size": "400×300×250 mm", "paper": "180 GSM BF 22"}, 7, 3, 62,
     [("k180", 520, 500), ("k140", 280, 500), ("starch", 32, 0), ("wire", 4, 0)]),
    ("ec", "FG-3P-302", "3-ply printed mailer 250×200×80 mm", {"ply": "3", "size": "250×200×80 mm", "print": "2 colour"}, 2, 2, 13,
     [("k120", 160, 800), ("starch", 7, 0), ("ink", 4, 0)]),
]

# number, customer, product, qty (boxes), price, order offset, earliest start offset, promised offset, priority, terms override
SALES_ORDERS = [
    ("SO-0109", "malnad", "b5", 4_800, 58, -6, 20, 40, 5, None),
    ("SO-0111", "arogya", "ph", 6_000, 62, -4, 3, 47, 5, 45),
    ("SO-0112", "annapoorna", "b3", 30_000, 19, -3, 0, 27, 5, None),
    ("SO-0113", "sharada", "b5", 3_000, 58, -2, 0, 22, 5, None),
    ("SO-0114", "hasiru", "ec", 25_000, 13, -1, 10, 42, 5, None),
    ("SO-0115", "uttara", "ec", 18_000, 14, 0, 15, 48, 5, None),
]

# Open receivables: number, customer, description, amount, invoice offset, due offset, promised offset, part-paid today
RECEIVABLES = [
    ("INV-2398", "nisarga", "5-ply shippers 450×300×300 mm, 25,000 boxes", 14_50_000, -42, -12, 41, 0),
    ("INV-2405", "arogya", "Pharma shippers 400×300×250 mm, 9,000 boxes", 5_58_000, -25, 5, None, 0),
    ("INV-2407", "sharada", "5-ply shippers with partitions, 6,000 boxes", 3_48_000, -46, 14, None, 0),
    ("INV-2412", "annapoorna", "3-ply cartons 300×200×150 mm, 60,000 boxes", 11_40_000, -8, 22, None, 4_00_000),
    ("INV-2414", "sanjeevini", "Pharma shippers 400×300×250 mm, 8,000 boxes", 4_96_000, -33, 27, None, 0),
    ("INV-2416", "hasiru", "Printed mailers 250×200×80 mm, 60,000 boxes", 7_80_000, -1, 44, None, 0),
    ("INV-2418", "uttara", "Printed mailers 250×200×80 mm, 50,000 boxes", 7_00_000, -2, 58, None, 0),
    ("INV-2419", "malnad", "5-ply export cartons, 22,000 boxes", 12_76_000, -1, 74, None, 0),
]

# Open payables: number, supplier, description, amount, bill offset, due offset
PAYABLES = [
    ("NRW/1188", "nelamangala", "Deliveries, last month", 1_90_000, -12, 3),
    ("SKP/4410", "sharavathi", "Fluting medium 140 GSM BF 18, 14,000 kg", 5_46_000, -51, 9),
    ("MPM/5521", "malaprabha", "Kraft reels 120 GSM BF 16, 28,000 kg", 10_08_000, -12, 33),
    ("VSW/0911", "vishwa", "Stitching wire 2.0 mm, 400 kg", 38_000, -12, 18),
    ("DSP/0763", "deccan", "Maize starch, 4,000 kg", 1_36_000, -10, 20),
    ("HKM/2207", "hemavathi", "Kraft reels 150 GSM BF 18, two lots, 45,000 kg", 18_00_000, -26, 34),
    ("MPM/5588", "malaprabha", "Kraft reels 120 GSM BF 16, 25,000 kg", 9_00_000, -1, 44),
    ("CLI/0342", "colourline", "Flexo ink, 180 kg", 46_800, -14, 31),
]

# Purchase orders: number, supplier, material, qty (grams), amount, ordered, arrival, payment due, terms, release-after payable
PURCHASE_ORDERS = [
    ("PO-0118", "malaprabha", "k120", 10_000 * KG, 3_60_000, -4, 2, None, "CREDIT", None),
    ("PO-0119", "bhadra", "k180", 11_000 * KG, 5_06_000, -1, None, 12, "ADVANCE", None),
    ("PO-0120", "colourline", "ink", 150 * KG, 39_000, -2, 5, None, "CREDIT", None),
    # The mill ships the next lot of 150 GSM reels only after its open bill is paid.
    ("PO-0121", "hemavathi", "k150", 12_000 * KG, 4_80_000, -2, None, None, "CREDIT", "HKM/2207"),
]

RECURRING = [
    # key, label, amount, day of month
    ("interest", "Interest on the cash credit", 1_09_000, 1),
    ("rent", "Shed rent", 1_20_000, 5),
    ("wages", "Wages, 35 workers", 6_30_000, 7),
    ("power", "Electricity, corrugator and boiler", 2_40_000, 10),
]


def seed_business(conn: sqlite3.Connection, business_id: str, anchor: date, *, is_sandbox: bool = False) -> None:
    rng = random.Random(2214)
    insert(conn, "business", {
        "id": business_id,
        "name": NAME,
        "owner_name": PEOPLE["OWNER"],
        "address": "Plot 42, 2nd Stage, Peenya Industrial Area, Bengaluru, Karnataka 560058",
        "gstin": "29AAKFT4821M1Z5",
        "udyam_number": "UDYAM-KR-03-0045821",
        "msme_category": "MICRO",
        "safety_buffer_paise": 5_00_000 * R,
        "default_customer_terms_days": 30,
        "default_supplier_terms_days": 45,
        "horizon_days": 90,
        "opening_balance_paise": 0,
        "is_sandbox": is_sandbox,
    })

    ids: dict[str, str] = {}

    for key, name_, city, desc, phone, msme, terms_type, terms_days, lead, tags, since in SUPPLIERS:
        ids[key] = f"{business_id}:p:{key}"
        insert(conn, "party", {
            "id": ids[key], "business_id": business_id, "kind": "SUPPLIER", "name": name_, "city": city,
            "description": desc, "phone": phone, "gstin": None,
            "udyam_number": f"UDYAM-KR-00-{rng.randint(1000000, 9999999)}" if msme else None,
            "msme_category": msme, "terms_type": terms_type, "terms_days": terms_days, "lead_time_days": lead,
            "tags_json": tags, "notes_json": [], "since": since,
        })
    for key, name_, city, desc, phone, terms_days, tags, since, _ in CUSTOMERS:
        ids[key] = f"{business_id}:p:{key}"
        notes = []
        if key == "nisarga":
            notes = [{"text": "Says retailers have not cleared their stock yet. Promised to clear INV-2398 by "
                              + _human(anchor + timedelta(days=41)) + ".", "by": "Suresh", "date": _d(anchor, -41)}]
        if key == "malnad":
            notes = [{"text": "New buyer. Export cartons need BF 18 reels; confirm the reel lot before production.",
                      "by": "Suresh", "date": _d(anchor, -6)}]
        insert(conn, "party", {
            "id": ids[key], "business_id": business_id, "kind": "CUSTOMER", "name": name_, "city": city,
            "description": desc, "phone": phone,
            "gstin": f"{'33' if city == 'Hosur' else '29'}AABC{key.upper()[:1]}{rng.randint(1000, 9999)}F1Z{rng.randint(1, 9)}",
            "udyam_number": None, "msme_category": None, "terms_type": "CREDIT", "terms_days": terms_days, "lead_time_days": 0,
            "tags_json": tags, "notes_json": notes, "since": since or _d(anchor, -60),
        })

    for key, sku, mname, unit, base, factor, sup, cost, _on_hand in MATERIALS:
        ids["m:" + key] = f"{business_id}:m:{key}"
        insert(conn, "material", {
            "id": ids["m:" + key], "business_id": business_id, "sku": sku, "name": mname, "unit": unit, "base_unit": base,
            "unit_factor": factor, "reorder_safety_days": 7, "primary_supplier_id": ids[sup], "avg_cost_paise": cost * R,
        })

    for key, sku, pname, spec, cost, days, price, recipe in PRODUCTS:
        ids["f:" + key] = f"{business_id}:f:{key}"
        insert(conn, "product", {
            "id": ids["f:" + key], "business_id": business_id, "sku": sku, "name": pname, "variant_json": spec,
            "production_cost_paise": cost * R, "production_days": days, "unit_price_paise": price * R,
        })
        for index, (mat, qty, wastage) in enumerate(recipe):
            insert(conn, "recipe_line", {
                "id": f"{ids['f:' + key]}:r{index}", "business_id": business_id, "product_id": ids["f:" + key],
                "material_id": ids["m:" + mat], "qty_per_piece": qty, "wastage_bp": wastage,
            })

    _seed_stock(conn, business_id, anchor, ids)

    for number, cust, prod, qty, price, ordered, earliest, promised, priority, terms in SALES_ORDERS:
        insert(conn, "sales_order", {
            "id": f"{business_id}:so:{number}", "business_id": business_id, "number": number, "customer_id": ids[cust],
            "product_id": ids["f:" + prod], "qty": qty, "unit_price_paise": price * R, "order_date": _d(anchor, ordered),
            "earliest_start_date": _d(anchor, earliest), "promised_date": _d(anchor, promised), "priority": priority,
            "stage": "PLANNED", "deposit_paise": 0, "collection_terms_days": terms,
        })

    invoice_ids: dict[str, str] = {}
    txn_rows: list[dict] = []
    for number, cust, desc, amount, inv_off, due_off, promised_off, part_paid in RECEIVABLES:
        invoice_ids[number] = f"{business_id}:inv:{number}"
        insert(conn, "invoice", {
            "id": invoice_ids[number], "business_id": business_id, "kind": "RECEIVABLE", "party_id": ids[cust],
            "number": number, "description": desc, "amount_paise": amount * R, "invoice_date": _d(anchor, inv_off),
            "due_date": _d(anchor, due_off), "promised_date": _d(anchor, promised_off) if promised_off is not None else None,
            "status": "PART_PAID" if part_paid else "OPEN",
        })
        if part_paid:
            txn_rows.append({"party_id": ids[cust], "direction": "IN", "amount_paise": part_paid * R, "date": _d(anchor, 0),
                             "medium": "RTGS", "reference": "R5512039874", "invoice_id": invoice_ids[number],
                             "details": f"{number} part payment"})

    for number, sup, desc, amount, bill_off, due_off in PAYABLES:
        invoice_ids[number] = f"{business_id}:inv:{number.replace('/', '-')}"
        insert(conn, "invoice", {
            "id": invoice_ids[number], "business_id": business_id, "kind": "PAYABLE", "party_id": ids[sup],
            "number": number, "description": desc, "amount_paise": amount * R, "invoice_date": _d(anchor, min(bill_off, -1)),
            "due_date": _d(anchor, due_off), "status": "OPEN",
        })

    for number, sup, mat, qty, amount, ordered, arrival, pay_due, terms, release in PURCHASE_ORDERS:
        insert(conn, "purchase_order", {
            "id": f"{business_id}:po:{number}", "business_id": business_id, "number": number, "supplier_id": ids[sup],
            "material_id": ids["m:" + mat], "qty": qty, "amount_paise": amount * R, "ordered_date": _d(anchor, ordered),
            "expected_arrival": _d(anchor, arrival) if arrival is not None else None,
            "payment_due": _d(anchor, pay_due) if pay_due is not None else None, "terms_type": terms,
            "release_after_invoice_id": invoice_ids[release] if release else None, "status": "ORDERED",
        })

    txn_rows.extend(_history(business_id, anchor, ids, rng, conn))
    for key, label, amount, day in RECURRING:
        insert(conn, "recurring_expense", {"id": f"{business_id}:rx:{key}", "business_id": business_id, "label": label,
                                           "amount_paise": amount * R, "day_of_month": day, "active": 1})
    insert(conn, "credit_facility", {
        "id": f"{business_id}:cf:adhoc", "business_id": business_id, "label": "Ad hoc limit on the cash credit (approved)",
        "approved_limit_paise": 15_00_000 * R, "annual_rate_bps": 1250, "drawdown_fee_paise": 15_000 * R,
        "available_from": _d(anchor, 0), "repayment_date": _d(anchor, 80),
    })

    txn_rows.sort(key=lambda row: (row["date"], row["direction"]))
    net = 0
    for index, row in enumerate(txn_rows):
        net += row["amount_paise"] if row["direction"] == "IN" else -row["amount_paise"]
        insert(conn, "txn", {"id": f"{business_id}:t:{index:04d}", "business_id": business_id, "status": "CLEARED", **row})
    first_date = txn_rows[0]["date"] if txn_rows else _d(anchor, 0)
    opening = TARGET_CASH * R - net
    conn.execute(
        "UPDATE business SET opening_balance_paise = ?, opening_balance_date = ? WHERE id = ?",
        (opening, (date.fromisoformat(first_date) - timedelta(days=1)).isoformat(), business_id),
    )


def _human(day: date) -> str:
    return f"{day.day} {day.strftime('%b')}"


# Last 30 days of reel use and arrivals (grams), so average daily use and cover have history.
USAGE = {
    "k120": [(-27, 7_200 * KG), (-20, 6_800 * KG), (-13, 7_500 * KG), (-6, 6_900 * KG)],
    "k150": [(-27, 6_400 * KG), (-20, 6_900 * KG), (-13, 6_600 * KG), (-6, 6_100 * KG)],
    "k140": [(-27, 3_600 * KG), (-20, 3_300 * KG), (-13, 3_500 * KG), (-6, 3_200 * KG)],
    "k180": [(-22, 2_400 * KG), (-9, 2_600 * KG)],
    "starch": [(-27, 1_000 * KG), (-20, 950 * KG), (-13, 1_050 * KG), (-6, 900 * KG)],
    "wire": [(-27, 90 * KG), (-20, 85 * KG), (-13, 95 * KG), (-6, 80 * KG)],
    "ink": [(-27, 45 * KG), (-20, 40 * KG), (-13, 50 * KG), (-6, 42 * KG)],
}
ARRIVALS = {
    "k120": [(-12, 28_000 * KG)], "k150": [(-50, 23_000 * KG), (-26, 22_000 * KG)], "k140": [(-51, 14_000 * KG)],
    "k180": [(-25, 8_000 * KG)], "starch": [(-10, 4_000 * KG)], "wire": [(-12, 400 * KG)], "ink": [(-14, 180 * KG)],
}
FINISHED = {"b3": 4_000, "b5": 600, "ph": 0, "ec": 2_500}


def _seed_stock(conn, business_id: str, anchor: date, ids: dict) -> None:
    rows = []
    for key, _sku, _name, _unit, _base, _factor, _sup, _cost, on_hand in MATERIALS:
        mid = ids["m:" + key]
        used = sum(q for _, q in USAGE.get(key, []))
        arrived = sum(q for off, q in ARRIVALS.get(key, []) if off > -45)
        opening = on_hand + used - arrived
        rows.append((mid, "MATERIAL", opening, "ADJUSTMENT", "Opening stock count", -45))
        for off, qty in ARRIVALS.get(key, []):
            if off > -45:
                rows.append((mid, "MATERIAL", qty, "PURCHASE_ARRIVAL", "Reel lot received" if key.startswith("k") else "Purchase arrival", off))
        for off, qty in USAGE.get(key, []):
            rows.append((mid, "MATERIAL", -qty, "PRODUCTION_USE", "Corrugator", off))
    for key, qty in FINISHED.items():
        if qty:
            rows.append((ids["f:" + key], "PRODUCT", qty, "ADJUSTMENT", "Opening stock count", -45))
    for index, (item_id, item_type, qty, reason, note, off) in enumerate(rows):
        insert(conn, "stock_movement", {
            "id": f"{business_id}:mv:{index:04d}", "business_id": business_id, "item_type": item_type, "item_id": item_id,
            "qty_delta": qty, "reason": reason, "ref": None, "note": note, "user_id": None, "date": _d(anchor, off),
        })


MEDIUMS = ["RTGS", "NEFT", "NEFT", "RTGS", "IMPS", "NEFT", "CHEQUE"]

# Monthly payment ranges for the supplier history (rupees).
SUPPLIER_MONTHLY = {
    "hemavathi": (12_00_000, 16_00_000), "malaprabha": (8_00_000, 11_00_000), "sharavathi": (4_00_000, 6_00_000),
    "bhadra": (2_00_000, 5_00_000), "deccan": (90_000, 1_40_000), "vishwa": (25_000, 45_000),
    "colourline": (30_000, 55_000), "nelamangala": (1_40_000, 2_10_000),
}


def _history(business_id: str, anchor: date, ids: dict, rng: random.Random, conn) -> list[dict]:
    """Synthetic paid invoices (the delay history the risk engine samples) and supplier payments."""
    txns: list[dict] = []
    for key, _name, _city, _desc, _phone, terms, _tags, _since, delays in CUSTOMERS:
        count = len(delays)
        for index, delay in enumerate(delays):
            due_off = -400 + int((index + 0.5) * (360 / max(count, 1))) + rng.randint(-6, 6)
            due_off = min(due_off, -45)
            paid_off = min(due_off + delay, -2)
            amount = rng.randrange(3_00_000, 12_00_000, 1_000)
            number = f"INV-H{key[:3].upper()}{index + 1:02d}"
            inv_id = f"{business_id}:inv:{number}"
            insert(conn, "invoice", {
                "id": inv_id, "business_id": business_id, "kind": "RECEIVABLE", "party_id": ids[key], "number": number,
                "description": "Boxes delivered", "amount_paise": amount * R, "invoice_date": _d(anchor, due_off - terms),
                "due_date": _d(anchor, due_off), "status": "PAID", "paid_date": _d(anchor, paid_off),
            })
            medium = rng.choice(MEDIUMS)
            txns.append({"party_id": ids[key], "direction": "IN", "amount_paise": amount * R, "date": _d(anchor, paid_off),
                         "medium": medium, "reference": _ref(medium, rng), "invoice_id": inv_id, "details": f"{number}"})
    for key, *_rest in SUPPLIERS:
        low, high = SUPPLIER_MONTHLY[key]
        for month in range(12, 0, -1):
            off = -month * 30 + rng.randint(-5, 5)
            value = rng.randrange(low, high, 1_000)
            medium = rng.choice(["NEFT", "RTGS", "RTGS", "NEFT"])
            txns.append({"party_id": ids[key], "direction": "OUT", "amount_paise": value * R, "date": _d(anchor, off),
                         "medium": medium, "reference": _ref(medium, rng), "invoice_id": None, "details": "Bill payment"})
    for month in range(12, 0, -1):
        for _key, label, amount, day in RECURRING:
            txns.append({"party_id": None, "direction": "OUT", "amount_paise": amount * R, "date": _d(anchor, -month * 30 + day),
                         "medium": "NEFT", "reference": _ref("NEFT", rng), "invoice_id": None, "details": label})
        txns.append({"party_id": None, "direction": "IN", "amount_paise": rng.randrange(40_000, 90_000, 500) * R,
                     "date": _d(anchor, -month * 30 + 12), "medium": "CASH", "reference": None, "invoice_id": None,
                     "details": "Kraft trimmings sold as scrap"})
    return txns


def _ref(medium: str, rng: random.Random) -> str | None:
    if medium == "CASH":
        return None
    if medium == "CHEQUE":
        return f"{rng.randint(100000, 999999)}"
    if medium == "UPI":
        return f"{rng.randint(10**11, 10**12 - 1)}"
    return f"{medium[0]}{rng.randint(10**9, 10**10 - 1)}"
