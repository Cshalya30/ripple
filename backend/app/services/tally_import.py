"""Compares a Tally export with what Ripple has, and saves it when the owner says so.

A Tally outstanding list is complete: a bill that is not in it has been settled. So the export updates the bills it names, adds the new ones
and, if the owner agrees, closes the rest. A bill that Ripple could not read is never treated as settled.
"""
from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP
from typing import Any

from ..core.db import bump_data_version, insert, query, query_one, today, tx, update
from ..records import repo
from ..records.tally import UNITS, TallyFile, read_date
from ..snapshot.builder import cleared_paid_by_invoice

NOTE = "From a Tally export"


def _name(value: str) -> str:
    return " ".join(value.split()).casefold()


def as_of(file: TallyFile) -> date | None:
    """The last date of the period printed above the headings, when there is one."""
    parts = (file.period or "").replace(" To ", " to ").split(" to ")
    return read_date(parts[-1].strip()) if len(parts) == 2 else None


def compare(business_id: str, file: TallyFile) -> dict[str, Any]:
    return _compare_stock(business_id, file) if file.report == "STOCK" else _compare_bills(business_id, file)


def _compare_bills(business_id: str, file: TallyFile) -> dict[str, Any]:
    parties = {p["id"]: p for p in query("SELECT id, name, kind FROM party WHERE business_id = ?", (business_id,))}
    paid = cleared_paid_by_invoice(query("SELECT invoice_id, amount_paise, status FROM txn WHERE business_id = ? AND invoice_id IS NOT NULL", (business_id,)))
    have = {}
    for inv in query("SELECT * FROM invoice WHERE business_id = ? AND kind = ?", (business_id, file.report)):
        have[(_name(parties[inv["party_id"]]["name"]) if inv["party_id"] in parties else "", _name(inv["number"]))] = inv
    new, changed, same, paid_here, named = [], [], [], [], set()
    for row in file.rows:
        inv = have.get((_name(row["party"]), _name(row["number"])))
        if inv is None:
            new.append(row)
            continue
        named.add(inv["id"])
        left = inv["amount_paise"] - paid.get(inv["id"], 0)
        if inv["status"] == "PAID" or left <= 0:
            paid_here.append({**row, "id": inv["id"]})
        elif (left, inv["due_date"], inv["invoice_date"]) == (row["amount_paise"], row["due_date"], row["date"]):
            same.append({**row, "id": inv["id"], "promised_date": inv["promised_date"]})
        else:
            changed.append({**row, "id": inv["id"], "promised_date": inv["promised_date"], "paid_paise": paid.get(inv["id"], 0),
                            "was": {"amount_paise": left, "due_date": inv["due_date"]}})
    unread = " ".join(item["text"] for item in file.left_out).casefold()
    missing = []
    for inv in have.values():
        left = inv["amount_paise"] - paid.get(inv["id"], 0)
        if inv["id"] in named or inv["status"] == "PAID" or left <= 0 or _name(inv["number"]) in unread:
            continue
        missing.append({"id": inv["id"], "party": parties.get(inv["party_id"], {}).get("name", ""), "number": inv["number"], "amount_paise": left, "due_date": inv["due_date"]})
    overdue = [r for r in new + changed + same if r["due_date"] < today().isoformat() and not r.get("promised_date")] if file.report == "RECEIVABLE" else []
    return {"new": new, "changed": changed, "same": same, "paid_here": paid_here, "missing": missing, "overdue": overdue}


def _scaled(quantity: str, factor: int) -> int:
    return int((Decimal(quantity) * factor).quantize(Decimal(1), rounding=ROUND_HALF_UP))


def _unit(row: dict[str, Any]) -> tuple[str, str, int]:
    """(unit shown, unit stored, stored units in one shown). Whole numbers are stored, so a unit Ripple does not know is kept in thousandths when it has decimals."""
    known = UNITS.get(row["unit"].lower().rstrip("."))
    whole = Decimal(row["quantity"]) == Decimal(row["quantity"]).to_integral_value()
    if known and (repo.MATERIAL_UNITS[known][2] > 1 or whole):
        return repo.MATERIAL_UNITS[known]
    shown = row["unit"] or "unit"
    return (shown, shown, 1) if whole else (shown, f"{shown}/1000", 1000)


def _compare_stock(business_id: str, file: TallyFile) -> dict[str, Any]:
    on_hand = {r["item_id"]: r["qty"] for r in query("SELECT item_id, SUM(qty_delta) AS qty FROM stock_movement WHERE business_id = ? GROUP BY item_id", (business_id,))}
    have = {}
    for m in query("SELECT id, name, unit, base_unit, unit_factor, book_qty, book_value_paise FROM material WHERE business_id = ?", (business_id,)):
        have[_name(m["name"])] = {**m, "table": "material"}
    for p in query("SELECT id, name, book_qty, book_value_paise FROM product WHERE business_id = ?", (business_id,)):
        have.setdefault(_name(p["name"]), {**p, "table": "product", "unit": "pc", "base_unit": "pc", "unit_factor": 1})
    new, changed, same, other_unit, named = [], [], [], [], set()
    for row in file.rows:
        item = have.get(_name(row["name"]))
        if item is None:
            new.append(row)
            continue
        named.add(item["id"])
        unit, ours = (UNITS.get(u.lower().rstrip("."), u) for u in (row["unit"], item["unit"]))
        factor = item["unit_factor"] or 1
        if row["unit"] and unit.casefold() != ours.casefold():
            other_unit.append({**row, "ours": item["unit"]})
            continue
        qty, now = _scaled(row["quantity"], factor), on_hand.get(item["id"], 0)
        entry = {**row, "id": item["id"], "table": item["table"], "qty": qty, "delta": qty - now, "factor": factor, "was": format(Decimal(now) / factor, "f"), "our_unit": item["unit"]}
        settled = qty == now and (row["value_paise"] is None or (item["book_qty"], item["book_value_paise"]) == (qty, row["value_paise"]))
        (same if settled else changed).append(entry)
    unread = " ".join(item["text"] for item in file.left_out).casefold()
    missing = [{"id": i["id"], "table": i["table"], "name": i["name"], "qty": on_hand[i["id"]], "was": format(Decimal(on_hand[i["id"]]) / (i["unit_factor"] or 1), "f"), "our_unit": i["unit"]}
               for key, i in have.items() if i["id"] not in named and on_hand.get(i["id"], 0) > 0 and key not in unread]
    return {"new": new, "changed": changed, "same": same, "other_unit": other_unit, "missing": missing}


def preview(business_id: str, file: TallyFile) -> dict[str, Any]:
    found = compare(business_id, file)
    printed = as_of(file)
    out: dict[str, Any] = {
        "report": file.report, "format": file.format, "company": file.company, "period": file.period, "as_of": printed.isoformat() if printed else None,
        "lines": file.lines, "understood": len(file.rows), "total_paise": file.total_paise, "file_total_paise": file.file_total_paise,
        "left_out": file.left_out, "columns": file.columns, "rows": [], "missing": found["missing"], "same": len(found["same"]),
        "paid_here": found.get("paid_here", []), "other_unit": found.get("other_unit", []),
        "overdue": {"count": len(found.get("overdue", [])), "amount_paise": sum(r["amount_paise"] for r in found.get("overdue", []))},
    }
    status = {r["line"]: s for s in ("new", "changed", "same", "paid_here", "other_unit") for r in found.get(s, [])}
    out["rows"] = [{**row, "status": status.get(row["line"], "new")} for row in file.rows]
    return out


def apply(business_id: str, user_id: str | None, files: list[TallyFile], *, close_missing: bool, overdue_days: int) -> dict[str, dict[str, int]]:
    """Saves the reviewed files together, or not at all."""
    done: dict[str, dict[str, int]] = {}
    with tx() as conn:
        for file in files:
            found = compare(business_id, file)  # again, inside the same transaction: records may have changed since the preview
            save = _save_stock if file.report == "STOCK" else _save_bills
            counts = {"added": len(found["new"]), "updated": len(found["changed"]), "same": len(found["same"]), "closed": len(found["missing"]) if close_missing else 0,
                      "left_out": len(file.left_out) + len(found.get("other_unit", [])) + len(found.get("paid_here", []))}
            save(conn, business_id, user_id, file, found, close_missing, overdue_days)
            done[file.report] = counts
        bump_data_version(conn, business_id)
    return done


def _save_bills(conn, business_id: str, user_id: str | None, file: TallyFile, found: dict[str, Any], close_missing: bool, overdue_days: int) -> None:
    del user_id
    kind = "CUSTOMER" if file.report == "RECEIVABLE" else "SUPPLIER"
    parties = {_name(p["name"]): p["id"] for p in query("SELECT id, name FROM party WHERE business_id = ? AND kind = ?", (business_id, kind))}
    business = query_one("SELECT default_customer_terms_days, default_supplier_terms_days FROM business WHERE id = ?", (business_id,))
    terms = business["default_customer_terms_days" if kind == "CUSTOMER" else "default_supplier_terms_days"]
    expected = (today() + timedelta(days=overdue_days)).isoformat()
    late = {(r["party"], r["number"]) for r in found["overdue"]}
    for row in found["new"]:
        key = _name(row["party"])
        if key not in parties:
            parties[key] = repo.new_id(business_id, "p")
            insert(conn, "party", {"id": parties[key], "business_id": business_id, "kind": kind, "name": row["party"], "terms_type": "CREDIT", "terms_days": terms,
                                   "lead_time_days": 0, "tags_json": [], "notes_json": [], "since": min(row["date"], today().isoformat())})
        insert(conn, "invoice", {"id": repo.new_id(business_id, "inv"), "business_id": business_id, "kind": file.report, "party_id": parties[key], "number": row["number"],
                                 "description": NOTE, "amount_paise": row["amount_paise"], "invoice_date": row["date"], "due_date": row["due_date"],
                                 "promised_date": expected if (row["party"], row["number"]) in late else None, "status": "OPEN"})
    for row in found["changed"]:
        changes = {"amount_paise": row["amount_paise"] + row["paid_paise"], "invoice_date": row["date"], "due_date": row["due_date"]}
        if (row["party"], row["number"]) in late:
            changes["promised_date"] = expected
        update(conn, "invoice", row["id"], business_id, changes)
    for row in found["same"]:
        if (row["party"], row["number"]) in late:
            update(conn, "invoice", row["id"], business_id, {"promised_date": expected})
    if close_missing:
        for row in found["missing"]:
            # No paid date: the export does not say when, and a guess would teach Ripple a false paying habit.
            update(conn, "invoice", row["id"], business_id, {"status": "PAID", "paid_date": None})


def _save_stock(conn, business_id: str, user_id: str | None, file: TallyFile, found: dict[str, Any], close_missing: bool, overdue_days: int) -> None:
    del file, overdue_days

    def move(table: str, item_id: str, delta: int) -> None:
        if delta:
            insert(conn, "stock_movement", {"id": repo.new_id(business_id, "mv"), "business_id": business_id, "item_type": "MATERIAL" if table == "material" else "PRODUCT", "item_id": item_id,
                                            "qty_delta": delta, "reason": "ADJUSTMENT", "ref": None, "note": NOTE, "user_id": user_id, "date": today().isoformat()})

    def cost(value: int | None, qty: int, factor: int) -> int:
        return (value * factor + qty // 2) // qty if value and qty else 0

    for row in found["new"]:
        unit, base, factor = _unit(row)
        qty, item_id = _scaled(row["quantity"], factor), repo.new_id(business_id, "m")
        insert(conn, "material", {"id": item_id, "business_id": business_id, "sku": repo._sku_for(business_id, row["name"]), "name": row["name"], "unit": unit, "base_unit": base,
                                  "unit_factor": factor, "reorder_safety_days": 7, "primary_supplier_id": None, "avg_cost_paise": cost(row["value_paise"], qty, factor),
                                  "book_qty": qty if row["value_paise"] is not None else None, "book_value_paise": row["value_paise"]})
        move("material", item_id, qty)
    for row in found["changed"]:
        move(row["table"], row["id"], row["delta"])
        if row["value_paise"] is not None:
            changes: dict[str, Any] = {"book_qty": row["qty"], "book_value_paise": row["value_paise"]}
            if row["table"] == "material" and row["qty"] and row["value_paise"]:
                changes["avg_cost_paise"] = cost(row["value_paise"], row["qty"], row["factor"])
            update(conn, row["table"], row["id"], business_id, changes)
    if close_missing:
        for row in found["missing"]:
            move(row["table"], row["id"], -row["qty"])
