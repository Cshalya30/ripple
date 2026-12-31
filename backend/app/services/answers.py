"""The three answers: Cash, Chase, Hold.

The baseline run says on which day the money runs out (or the bank limit breaks) and by how much. This module looks for one way out of
each kind and then runs the engine again with only that change made. An answer is called enough only if that run stays inside the limit
on every day that was checked. Nothing here is estimated: a quick sum picks which dates are worth trying, the engine decides.

Checked days: from today to `CHECK_DAYS` after the first day over, or the end of the forecast. If the limit breaks again after that, the
answer says so (`later_break`), because one phone call cannot fix a gap three months away.
"""
from __future__ import annotations

import threading
from datetime import date, timedelta
from itertools import combinations
from typing import Any

from ..simulation.schemas import BusinessSnapshot, Event, EventType, Scenario
from .runs import Run, run_variant

CHECK_DAYS = 30
MAX_TRIES = 12
MAX_PURCHASES = 8
CASH_EVENT = "cash-arranged"

_cache: dict[str, dict[str, Any]] = {}
_lock = threading.Lock()


def answers(run: Run) -> dict[str, Any]:
    with _lock:
        if run.id in _cache:
            return _cache[run.id]
    result = _answers(run)
    with _lock:
        _cache[run.id] = result
        while len(_cache) > 50:
            _cache.pop(next(iter(_cache)))
    return result


class _Trial:
    """One engine run with one change made, read only over the checked days."""

    def __init__(self, run: Run, end: int, changes: list[dict[str, Any]], snapshot: BusinessSnapshot | None = None):
        scenario = Scenario(scenario_id="answer", changes=changes) if changes else None
        self.result, derived = run_variant(run.built, snapshot or run.built.snapshot, scenario, 0)
        self.all = derived["series"]
        self.series = self.all[:end + 1]
        self.worst = min(self.series, key=lambda p: (p["net_paise"], p["day"]))
        self.enough = self.worst["net_paise"] >= 0
        self.over = next((p for p in self.series if p["net_paise"] < 0), None)
        self.later = next((p for p in self.all[end + 1:] if p["net_paise"] < 0), None)
        self.late = {o.order_id: o.delivery_lateness_days if o.status == "DELIVERED" else None for o in self.result.order_results}

    def view(self) -> dict[str, Any]:
        return {
            "enough": self.enough,
            "lowest": {"date": self.worst["date"], "room_paise": self.worst["net_paise"]},
            "still_over": None if self.over is None else {"date": self.over["date"], "over_paise": -self.over["net_paise"]},
            "later_break": None if self.later is None else {"date": self.later["date"], "over_paise": -self.later["net_paise"]},
            "series": [{"day": p["day"], "date": p["date"], "room_paise": p["net_paise"], "used_paise": p.get("used_paise")} for p in self.series],
            # Orders that leave after the day they were promised, in this run. None means it does not leave within the forecast.
            "late_orders": [{"order_id": o, "days": d} for o, d in sorted(self.late.items()) if d is None or d > 0],
        }


def _answers(run: Run) -> dict[str, Any]:
    series = run.derived["series"]
    first = next((p for p in series if p["net_paise"] < 0), None)
    bank = run.derived["summary"].get("bank")
    out: dict[str, Any] = {"has_bank": bank is not None, "usable_limit_paise": bank["usable_limit_paise"] if bank else None, "check_days": CHECK_DAYS}
    if first is None:
        lowest = min(series, key=lambda p: (p["net_paise"], p["day"]))
        return out | {"state": "CLEAR", "checked_until": series[-1]["date"], "lowest": {"date": lowest["date"], "room_paise": lowest["net_paise"]}}
    end = min(len(series) - 1, first["day"] + CHECK_DAYS)
    base = _Trial(run, end, [])
    cash, plan = _cash(run, base, first, end)
    found = {"cash": cash, "chase": _chase(run, base, first, end), "hold": _hold(run, base, plan, first, end)}
    return out | {
        "state": "OVER", "checked_until": series[end]["date"],
        "over": {"day": first["day"], "date": first["date"], "over_paise": -first["net_paise"]},
        "worst": {"date": base.worst["date"], "over_paise": -base.worst["net_paise"]},
        "nothing": base.view(), "answers": found, "overdue": _overdue(run, found["chase"], first, end), "none_enough": not any(a["enough"] for a in found.values()),
    }


# ---------------------------------------------------------------- Cash

def _with_cash(run: Run, amount: int, when: date, back: date | None = None) -> BusinessSnapshot:
    snapshot = run.built.snapshot.model_copy(deep=True)
    snapshot.events.append(Event(id=CASH_EVENT, type=EventType.CASH_RECEIPT, earliest_date=when, amount_paise=amount,
                                 assumptions=["What if: this much cash is arranged by this date."]))
    if back is not None:
        snapshot.events.append(Event(id=f"{CASH_EVENT}-back", type=EventType.OTHER_EXPENSE, earliest_date=back, due_date=back, amount_paise=amount,
                                     assumptions=["What if: the arranged cash is given back on this date."]))
    return snapshot


def _cash(run: Run, base: _Trial, first: dict[str, Any], end: int) -> tuple[dict[str, Any], _Trial]:
    by = date.fromisoformat(first["date"])
    amount = -base.worst["net_paise"]
    trial = _Trial(run, end, [], _with_cash(run, amount, by))
    for _ in range(MAX_TRIES):
        if trial.enough:
            break
        amount -= trial.worst["net_paise"]
        trial = _Trial(run, end, [], _with_cash(run, amount, by))
    if trial.enough and 0 < trial.worst["net_paise"] < amount:  # less may do, because arranged cash also saves interest
        less = _Trial(run, end, [], _with_cash(run, amount - trial.worst["net_paise"], by))
        if less.enough:
            amount, trial = amount - trial.worst["net_paise"], less
    answer = {"kind": "CASH", "amount_paise": amount, "by": by.isoformat(), "give_back": None} | trial.view()
    if trial.enough:
        tries = 0
        for point in trial.series[first["day"] + 1:]:
            if min(p["net_paise"] for p in trial.series[point["day"]:]) < amount:
                continue
            tries += 1
            if tries > 4:
                break
            if _Trial(run, end, [], _with_cash(run, amount, by, date.fromisoformat(point["date"]))).enough:
                answer["give_back"] = point["date"]
                break
    return answer, trial


# ---------------------------------------------------------------- Chase

def _chase(run: Run, base: _Trial, first: dict[str, Any], end: int) -> dict[str, Any]:
    start, by = run.built.snapshot.start_date, date.fromisoformat(first["date"])
    comes = {r.id: r.actual_execution_date for r in base.result.event_results}
    due, early = [], []
    for event in run.built.snapshot.events:
        info = run.built.meta["events"].get(event.id, {})
        if event.type != EventType.CASH_RECEIPT or info.get("receipt_kind") != "FIXED_DATE" or info.get("disputed"):
            continue
        expected = comes.get(event.id)
        if expected is not None and expected <= by:
            continue
        bill = {
            "event_id": event.id, "invoice_id": info["record_id"], "invoice_number": info["invoice_number"], "party_id": info["party_id"], "party_name": info["party_name"],
            "amount_paise": event.amount_paise, "due_date": info["due_date"], "expected_date": expected.isoformat() if expected else None,
            "days_late": max(0, (expected - date.fromisoformat(info["due_date"])).days) if expected else None, "not_due_yet": date.fromisoformat(info["due_date"]) > by,
        }
        (early if bill["not_due_yet"] else due).append(bill)
    none = {"kind": "CHASE", "enough": False, "bills": [], "by": by.isoformat(), "amount_paise": 0}
    if not due and not early:
        return none
    gap = -first["net_paise"]
    due.sort(key=lambda b: (b["amount_paise"], b["due_date"], b["event_id"]))
    early.sort(key=lambda b: (b["due_date"], b["amount_paise"], b["event_id"]))

    def options():
        # Money already due by that day first, and the fewest calls. Bills that are not due yet only if that is not enough.
        for pool in (due, early):
            yield from ([b] for b in pool)
        for size in (2, 3):
            yield from (list(c) for c in combinations(due[-6:], size))
        for size in (2, 3):
            yield from (list(c) for c in combinations((due[-3:] + early[:4]), size))

    def attempt(bills: list[dict[str, Any]]) -> _Trial:
        return _Trial(run, end, [{"type": "MOVE_RECEIPT_DATE", "event_id": b["event_id"], "new_earliest_date": max(start, by).isoformat(),
                                  "assumption": f"What if: {b['party_name']} pays {b['invoice_number']} by {by.isoformat()}."} for b in bills])

    best: tuple[list[dict[str, Any]], _Trial] | None = None
    tries = 0
    for bills in options():
        if sum(b["amount_paise"] for b in bills) < gap:
            continue  # cannot even cover the first day
        tries += 1
        if tries > MAX_TRIES:
            break
        trial = attempt(bills)
        if best is None or trial.enough or trial.worst["net_paise"] > best[1].worst["net_paise"]:
            best = (bills, trial)
        if trial.enough:
            break
    if best is None:  # everything together is still too little; show what the biggest ones would do
        bills = sorted(due + early, key=lambda b: (b["not_due_yet"], -b["amount_paise"]))[:3]
        best = (bills, attempt(bills))
    bills, trial = best
    return {"kind": "CHASE", "bills": bills, "by": by.isoformat(), "amount_paise": sum(b["amount_paise"] for b in bills)} | trial.view()


def _overdue(run: Run, chase: dict[str, Any], first: dict[str, Any], end: int) -> list[dict[str, Any]]:
    """Bills already past their date that are not in the Chase answer, each with whether it would be enough on its own."""
    start, chosen = run.built.snapshot.start_date, {b["event_id"] for b in chase["bills"]}
    rows = []
    for event in run.built.snapshot.events:
        info = run.built.meta["events"].get(event.id, {})
        if event.type != EventType.CASH_RECEIPT or info.get("receipt_kind") != "FIXED_DATE" or info.get("disputed") or event.id in chosen:
            continue
        if date.fromisoformat(info["due_date"]) < start:
            rows.append((event, info))
    rows.sort(key=lambda r: (-(r[0].amount_paise or 0), r[0].id))
    out = []
    for event, info in rows[:MAX_TRIES]:
        enough = (event.amount_paise or 0) >= -first["net_paise"] and _Trial(run, end, [
            {"type": "MOVE_RECEIPT_DATE", "event_id": event.id, "new_earliest_date": max(start, date.fromisoformat(first["date"])).isoformat(),
             "assumption": f"What if: {info['party_name']} pays {info['invoice_number']} by {first['date']}."}]).enough
        out.append({"invoice_id": info["record_id"], "party_name": info["party_name"], "amount_paise": event.amount_paise, "enough": enough})
    return out


# ---------------------------------------------------------------- Hold

def _hold(run: Run, base: _Trial, plan: _Trial, first: dict[str, Any], end: int) -> dict[str, Any]:
    """Move one purchase to the first date it fits. `plan` is the run where nothing is held up, so its order dates are the ones to compare with."""
    start = run.built.snapshot.start_date
    none = {"kind": "HOLD", "enough": False, "purchase": None}
    purchases: dict[str, dict[str, Any]] = {}
    for event in run.built.snapshot.events:
        info = run.built.meta["events"].get(event.id, {})
        if info.get("record_type") == "purchase_order":
            entry = purchases.setdefault(info["record_id"], {"info": info})
            entry["pay" if event.type == EventType.SUPPLIER_PAYMENT else "arrive"] = event
    comes = {r.id: r.actual_execution_date for r in plan.result.event_results}
    rows = []
    for record_id, entry in purchases.items():
        pay = entry.get("pay")
        paid_on = comes.get(pay.id) if pay else None
        if paid_on is None or (paid_on - start).days > first["day"]:
            continue  # paid after the bad day, so moving it cannot help that day
        rows.append((record_id, entry, (paid_on - start).days))
    rows.sort(key=lambda r: (-(r[1]["pay"].amount_paise or 0), r[0]))
    room = [p["net_paise"] for p in base.series]
    found: list[tuple[tuple, dict[str, Any], _Trial]] = []
    fallback: tuple[dict[str, Any], _Trial] | None = None
    for record_id, entry, day in rows[:MAX_PURCHASES]:
        pay, info = entry["pay"], entry["info"]
        amount = pay.amount_paise or 0
        moves_payment = pay.due_date is not None
        without = [r + (amount if t >= day else 0) for t, r in enumerate(room)]
        fits = [t for t in range(first["day"] + 1, end + 1) if min(without[:t]) >= 0 and min(without[t:]) >= amount]
        original = pay.due_date if moves_payment else (comes.get(entry["arrive"].id) if entry.get("arrive") else None)
        if original is None:
            continue
        for new_day in fits[:4] or [end]:
            shift = new_day - day
            snapshot = run.built.snapshot.model_copy(deep=True)
            for event in snapshot.events:
                if moves_payment and event.id == pay.id:
                    event.earliest_date = event.due_date = original + timedelta(days=shift)
                elif not moves_payment and event.id == entry["arrive"].id:
                    event.earliest_date = original + timedelta(days=shift)
            trial = _Trial(run, end, [], snapshot)
            orders = []
            for order_id, late in trial.late.items():
                was = plan.late.get(order_id)
                if late is None and was is not None:
                    orders.append({"order_id": order_id, "days": None})
                elif late is not None and was is not None and late > max(0, was):
                    orders.append({"order_id": order_id, "days": late - max(0, was)})
            orders.sort(key=lambda o: (o["days"] is not None, -(o["days"] or 0), o["order_id"]))
            view = {"record_id": record_id, "event_id": pay.id, "number": info["po_number"], "party_id": info["party_id"], "party_name": info["party_name"],
                    "what": _what(run, entry), "amount_paise": amount, "from": original.isoformat(), "to": (original + timedelta(days=shift)).isoformat(),
                    "moves": "PAYMENT" if moves_payment else "DELIVERY", "days": shift, "orders": orders,
                    "money_in": _money_in(run, trial, day, new_day) if trial.enough else []}
            if trial.enough:
                slip = sum(o["days"] if o["days"] is not None else 365 for o in orders)
                found.append(((slip, shift, -amount, record_id), view, trial))
                break
            if fallback is None or trial.worst["net_paise"] > fallback[1].worst["net_paise"]:
                fallback = (view, trial)
    if found:
        _, view, trial = min(found, key=lambda f: f[0])
    elif fallback:
        view, trial = fallback
    else:
        return none
    return {"kind": "HOLD", "purchase": view, "by": first["date"]} | trial.view()


def _money_in(run: Run, trial: _Trial, after: int, until: int) -> list[dict[str, Any]]:
    """Why waiting works: the buyers' money that comes in after the old date and by the new one."""
    start, rows = run.built.snapshot.start_date, []
    amounts = {e.id: e.amount_paise for e in run.built.snapshot.events}
    for r in trial.result.event_results:
        if r.type == EventType.CASH_RECEIPT and r.actual_execution_date and after < (r.actual_execution_date - start).days <= until:
            info = run.built.meta["events"].get(r.id, {})
            rows.append({"party_name": info.get("party_name"), "amount_paise": amounts.get(r.id) or 0, "date": r.actual_execution_date.isoformat()})
    return sorted(rows, key=lambda r: (-r["amount_paise"], r["date"]))


def _what(run: Run, entry: dict[str, Any]) -> str | None:
    arrive = entry.get("arrive")
    if arrive is None or not arrive.inventory_quantities:
        return None
    return run.built.meta["materials"].get(arrive.inventory_quantities[0].material_id, {}).get("name")
