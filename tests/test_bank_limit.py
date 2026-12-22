"""Phase 1: the cash credit / overdraft limit in the engine, the drawing power sum, and the API around them."""
from __future__ import annotations

import random
import unittest
from datetime import date, timedelta

import support  # noqa: F401  (sets the environment before the app is imported)
from support import sandbox, signed_in

from backend.app.services import bank
from backend.app.simulation.engine import simulate
from backend.app.simulation.schemas import BankLimit, BusinessSnapshot, Event, EventType, InventoryQuantity, Order, Dependency

START = date(2027, 1, 14)
R = 100  # paise in a rupee


def d(day: int) -> date:
    return START + timedelta(days=day)


def money(kind: str, name: str, day: int, rupees: int) -> Event:
    return Event(id=name, type=EventType[kind], earliest_date=d(day), due_date=d(day), amount_paise=rupees * R)


def snap(events, limit=100_000, used=0, power=None, rate=0, horizon=30, orders=(), cash=0) -> BusinessSnapshot:
    return BusinessSnapshot(business_id="t", start_date=START, horizon_days=horizon, opening_cash_paise=cash * R, orders=list(orders), events=list(events),
                            bank_limit=BankLimit(id="cc", sanctioned_limit_paise=limit * R, drawing_power_paise=None if power is None else power * R,
                                                 opening_used_paise=used * R, annual_interest_rate_bps=rate))


class DrawingPower(unittest.TestCase):
    def test_worked_example(self):
        got = bank.drawing_power(28_00_000 * R, 8_00_000 * R, 45_00_000 * R, 2500, 4000)
        self.assertEqual(got, {"net_stock_paise": 20_00_000 * R, "from_stock_paise": 15_00_000 * R, "from_debtors_paise": 27_00_000 * R, "drawing_power_paise": 42_00_000 * R})

    def test_unpaid_suppliers_above_stock_do_not_eat_into_debtors(self):
        self.assertEqual(bank.drawing_power(100, 500, 1000, 2500, 4000)["drawing_power_paise"], 600)

    def test_margins_round_down_and_stay_whole_paise(self):
        for stock, unpaid, debtors, sm, dm in [(101, 0, 0, 2500, 0), (0, 0, 101, 0, 3333), (999_999, 1, 777, 1, 9999)]:
            got = bank.drawing_power(stock, unpaid, debtors, sm, dm)["drawing_power_paise"]
            self.assertIsInstance(got, int)
            self.assertLessEqual(got, max(0, stock - unpaid) * (10_000 - sm) / 10_000 + debtors * (10_000 - dm) / 10_000)

    def test_months_clip_to_the_end_of_a_short_month(self):
        self.assertEqual(bank.add_months(date(2026, 11, 30), 3), date(2027, 2, 28))
        self.assertEqual(bank.add_months(date(2026, 12, 31), 3), date(2027, 3, 31))

    def test_statement_age_states(self):
        st = {"as_of": "2026-12-31"}
        self.assertEqual(bank.statement_age(st, 3, date(2027, 1, 14))["state"], "OK")
        self.assertEqual(bank.statement_age(st, 3, date(2027, 3, 16))["state"], "GETTING_OLD")
        self.assertEqual(bank.statement_age(st, 3, date(2027, 3, 31))["state"], "GETTING_OLD")
        old = bank.statement_age(st, 3, date(2027, 4, 1))
        self.assertEqual((old["state"], old["too_old_from"]), ("TOO_OLD", "2027-04-01"))
        self.assertEqual(bank.statement_age(None, 3, date(2027, 4, 1))["state"], "NONE")


class EngineWithALimit(unittest.TestCase):
    def test_usable_limit_is_the_lower_of_the_two(self):
        self.assertEqual(snap([], limit=100, power=80).bank_limit.usable_paise, 80 * R)
        self.assertEqual(snap([], limit=100, power=180).bank_limit.usable_paise, 100 * R)
        self.assertEqual(snap([], limit=100).bank_limit.usable_paise, 100 * R)

    def test_every_day_has_used_and_room(self):
        r = simulate(snap([money("OTHER_EXPENSE", "rent", 2, 30_000), money("CASH_RECEIPT", "in", 5, 50_000)], used=40_000))
        by = {b.day: b.bank for b in r.daily_balances}
        self.assertEqual((by[0].used_paise, by[0].room_paise), (40_000 * R, 60_000 * R))
        self.assertEqual((by[2].used_paise, by[2].room_paise), (70_000 * R, 30_000 * R))
        self.assertEqual((by[5].used_paise, by[5].room_paise), (20_000 * R, 80_000 * R))
        self.assertEqual(len(by), 30)

    def test_a_payment_waits_when_it_would_cross_the_limit(self):
        r = simulate(snap([money("SUPPLIER_PAYMENT", "steel", 2, 70_000), money("CASH_RECEIPT", "in", 6, 10_000)], used=40_000))
        pay = next(e for e in r.event_results if e.id == "steel")
        self.assertEqual(pay.actual_execution_date, d(6))
        self.assertEqual(pay.blocking_history[0].reasons[0].details["shortfall_paise"], 10_000 * R)
        self.assertGreaterEqual(min(b.bank.room_paise for b in r.daily_balances), 0)

    def test_already_over_the_limit_opens_below_zero_and_free_steps_still_run(self):
        order = Order(id="O", customer_id="c", promised_delivery_date=d(5), material_requirements=[], production_start_cost_paise=0, production_duration_days=2)
        steps = [Event(id="s", type=EventType.PRODUCTION_START, order_id="O", earliest_date=d(0)),
                 Event(id="c", type=EventType.PRODUCTION_COMPLETE, order_id="O", earliest_date=d(0), dependencies=[Dependency(predecessor_event_id="s", lag_days=2)]),
                 Event(id="x", type=EventType.DELIVERY, order_id="O", earliest_date=d(0), dependencies=[Dependency(predecessor_event_id="c", lag_days=0)])]
        r = simulate(snap(steps + [money("CASH_RECEIPT", "small", 1, 1_000)], used=120_000, orders=[order]))
        self.assertEqual(r.daily_balances[0].bank.room_paise, -20_000 * R)
        self.assertEqual(r.daily_balances[1].bank.room_paise, -19_000 * R)  # a receipt while still over must not trip the engine's own check
        self.assertEqual(r.order_results[0].delivery_date, d(2))

    def test_interest_is_simple_daily_and_debited_at_month_end(self):
        r = simulate(snap([], limit=100_000, used=36_500, rate=1000))  # 10% a year on 36,500 is 10 rupees a day; 14 to 31 Jan is 18 days
        jan31 = r.daily_balances[17]
        self.assertEqual(jan31.date, date(2027, 1, 31))
        self.assertEqual(jan31.bank.interest_paise, 180 * R)
        self.assertEqual(jan31.bank.used_paise, 36_680 * R)
        self.assertEqual(sum(b.bank.interest_paise for b in r.daily_balances), r.transaction_totals["bank_interest_paise"])

    def test_interest_rounds_up_to_a_whole_paisa_and_can_push_over(self):
        r = simulate(snap([], limit=1_000, used=1_000, rate=1))
        self.assertEqual(r.daily_balances[17].bank.interest_paise, 1)  # 1,00,000 paise x 1 bp x 18 days / (10,000 x 365) = 0.49 paise, rounded up
        self.assertLess(r.daily_balances[17].bank.room_paise, 0)

    def test_no_interest_on_money_in_the_account(self):
        r = simulate(snap([], cash=5_000, rate=1000))
        self.assertEqual(r.transaction_totals["bank_interest_paise"], 0)
        self.assertEqual((r.daily_balances[3].bank.used_paise, r.daily_balances[3].bank.room_paise), (0, 105_000 * R))

    def test_a_run_without_a_limit_has_no_bank_fields_at_all(self):
        plain = BusinessSnapshot(business_id="t", start_date=START, horizon_days=3, opening_cash_paise=100)
        self.assertNotIn("bank_limit", plain.model_dump(mode="json"))
        out = simulate(plain).model_dump(mode="json")
        self.assertNotIn("bank", out["daily_balances"][0])
        self.assertNotIn("bank_interest_paise", out["transaction_totals"])

    def test_a_limit_equals_the_same_cash_when_there_is_no_interest(self):
        """The limit must not change scheduling: 60,000 of room behaves like 60,000 in hand. Checked on 60 random businesses."""
        rng = random.Random(7)
        for _ in range(60):
            events = [money(rng.choice(["CASH_RECEIPT", "SUPPLIER_PAYMENT", "OTHER_EXPENSE"]), f"e{i}", rng.randrange(28), rng.randrange(1, 60_000)) for i in range(20)]
            with_limit = simulate(snap(events, limit=100_000, used=40_000))
            cash = BusinessSnapshot(business_id="t", start_date=START, horizon_days=30, opening_cash_paise=60_000 * R, events=events)
            plain = simulate(cash)
            self.assertEqual([b.cash_paise for b in with_limit.daily_balances], [b.cash_paise for b in plain.daily_balances])
            self.assertEqual([(e.id, e.actual_execution_date) for e in with_limit.event_results], [(e.id, e.actual_execution_date) for e in plain.event_results])

    def test_money_is_conserved_and_the_run_is_repeatable(self):
        rng = random.Random(11)
        for _ in range(40):
            events = [money(rng.choice(["CASH_RECEIPT", "SUPPLIER_PAYMENT", "OTHER_EXPENSE"]), f"e{i}", rng.randrange(28), rng.randrange(1, 60_000)) for i in range(20)]
            s = snap(events, limit=rng.randrange(1, 200_000), used=rng.randrange(0, 150_000), rate=1100)
            a, b = simulate(s), simulate(s)
            self.assertEqual(a.model_dump(mode="json"), b.model_dump(mode="json"))
            t = a.transaction_totals
            self.assertEqual(a.daily_balances[-1].cash_paise, s.opening_available_paise + t["cash_receipts_paise"] - t["ordinary_payments_paise"] - t["bank_interest_paise"])
            for day in a.daily_balances:
                self.assertEqual(day.bank.limit_paise - day.bank.used_paise, min(day.bank.room_paise, day.bank.limit_paise))


BODY = {"label": "Cash credit", "kind": "CC", "sanctioned_limit_paise": 50_00_000 * R, "annual_rate_bps": 1100, "used_today_paise": 12_34_567 * R}


class BankApi(unittest.TestCase):
    def test_add_change_and_remove(self):
        c = sandbox()
        self.assertIsNone(c.get("/api/bank").json()["account"])
        before = c.get("/api/book/summary").json()
        self.assertNotIn("bank", before["summary"])
        out = c.put("/api/bank", json=BODY)
        self.assertEqual(out.status_code, 200, out.text)
        account = out.json()["account"]
        self.assertEqual((account["used_paise"], account["room_paise"], account["usable_limit_paise"]), (12_34_567 * R, 37_65_433 * R, 50_00_000 * R))
        self.assertIn("NO_STATEMENT", account["warnings"])
        self.assertEqual(len(out.json()["days"]), out.json()["forecast"] and c.get("/api/today").json()["horizon_days"])
        first = out.json()["days"][0]
        self.assertEqual(first["used_paise"] + first["room_paise"], first["limit_paise"])
        c.put("/api/bank", json={**BODY, "used_today_paise": 0})
        self.assertEqual(c.get("/api/bank").json()["account"]["used_paise"], 0)
        self.assertEqual(c.delete("/api/bank").status_code, 200)
        self.assertIsNone(c.get("/api/bank").json()["account"])
        self.assertEqual(c.delete("/api/bank").status_code, 404)

    def test_every_screen_still_opens_with_a_bank_limit(self):
        c = sandbox()
        c.put("/api/bank", json=BODY)
        for path in ("/api/today", "/api/alerts", "/api/book/summary", "/api/engine/run", "/api/engine/day/0", "/api/fixes", "/api/guard", "/api/export/company/datasheet.csv"):
            self.assertEqual(c.get(path).status_code, 200, path)

    def test_a_tight_limit_reports_the_first_day_over_and_by_how_much(self):
        c = sandbox()
        c.put("/api/bank", json={**BODY, "sanctioned_limit_paise": 20_00_000 * R, "used_today_paise": 19_50_000 * R, "annual_rate_bps": 0})
        body = c.get("/api/bank").json()
        over = body["forecast"]["first_day_over"]
        self.assertIsNotNone(over)
        day = body["days"][over["day"]]
        self.assertEqual(over["over_paise"], -day["room_paise"])
        self.assertEqual(day["used_paise"] - day["limit_paise"], over["over_paise"])
        self.assertTrue(all(p["room_paise"] >= 0 for p in body["days"][:over["day"]]))

    def test_bad_input_is_refused(self):
        c = sandbox()
        for change in ({"sanctioned_limit_paise": 0}, {"sanctioned_limit_paise": 1.5}, {"sanctioned_limit_paise": "100"}, {"annual_rate_bps": -1}, {"stock_margin_bps": 10_001},
                       {"debtor_age_days": 0}, {"label": "   "}, {"kind": "TERM"}, {"used_today_paise": -5}, {"business_id": "mahalakshmi"}):
            self.assertEqual(c.put("/api/bank", json={**BODY, **change}).status_code, 422, change)

    def test_supervisor_cannot_see_or_change_it_and_the_shared_demo_is_protected(self):
        s = signed_in("supervisor@ripple.demo")
        self.assertEqual(s.get("/api/bank").status_code, 403)
        self.assertEqual(s.put("/api/bank", json=BODY).status_code, 403)
        self.assertEqual(signed_in().put("/api/bank", json=BODY).status_code, 403)

    def test_one_business_cannot_see_the_others_account(self):
        a, b = sandbox(), sandbox()
        a.put("/api/bank", json=BODY)
        self.assertIsNone(b.get("/api/bank").json()["account"])


if __name__ == "__main__":
    unittest.main()
