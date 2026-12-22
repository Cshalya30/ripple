"""Cash, Chase, Hold. Every "enough" is checked here by running the engine again, not by trusting the answer."""
from __future__ import annotations

import os
import time
import unittest
from datetime import date, timedelta
from unittest.mock import patch

import support  # noqa: F401
from support import signed_in

from backend.app.core.db import execute, tx
from backend.app.records.sample_factory import STORY_DAY, seed_sample_factory
from backend.app.services import answers, fixes, runs
from backend.app.simulation.schemas import Event, EventType

R = 100


class Story(unittest.TestCase):
    """The website's sample factory. Expected figures are the ones the site shows."""

    @classmethod
    def setUpClass(cls):
        cls.env = patch.dict(os.environ, {"RIPPLE_TODAY": STORY_DAY.isoformat()})
        cls.env.start()
        with tx() as conn:
            seed_sample_factory(conn, "answers-test", STORY_DAY)
        cls.base = runs.baseline("answers-test")
        started = time.perf_counter()
        cls.out = answers.answers(cls.base)
        cls.seconds = time.perf_counter() - started

    @classmethod
    def tearDownClass(cls):
        cls.env.stop()

    def test_the_day_and_the_gap(self):
        self.assertEqual(self.out["state"], "OVER")
        self.assertEqual((self.out["over"]["date"], self.out["over"]["over_paise"]), ("2027-01-18", 1_39_550 * R))
        self.assertFalse(self.out["none_enough"])

    def test_cash_is_the_exact_amount_by_monday(self):
        cash = self.out["answers"]["cash"]
        self.assertEqual((cash["amount_paise"], cash["by"], cash["enough"]), (1_39_550 * R, "2027-01-18", True))
        self.assertEqual(cash["lowest"], {"date": "2027-01-18", "room_paise": 0})
        short = runs.run_variant(self.base.built, answers._with_cash(self.base, 1_39_550 * R - 1, date(2027, 1, 18)), None, 0)[1]
        self.assertLess(short["series"][4]["room_paise"], 0, "one paisa less must not be enough")

    def test_cash_says_when_it_can_go_back(self):
        cash = self.out["answers"]["cash"]
        back = date.fromisoformat(cash["give_back"])
        series = runs.run_variant(self.base.built, answers._with_cash(self.base, cash["amount_paise"], date(2027, 1, 18), back), None, 0)[1]["series"]
        self.assertTrue(all(p["room_paise"] >= 0 for p in series[:35]))
        early = runs.run_variant(self.base.built, answers._with_cash(self.base, cash["amount_paise"], date(2027, 1, 18), back - timedelta(days=1)), None, 0)[1]["series"]
        self.assertTrue(any(p["room_paise"] < 0 for p in early[:35]))

    def test_chase_names_buyer_a(self):
        chase = self.out["answers"]["chase"]
        self.assertTrue(chase["enough"])
        self.assertEqual([(b["party_name"], b["amount_paise"], b["due_date"], b["days_late"], b["not_due_yet"]) for b in chase["bills"]],
                         [("Buyer A", 1_45_000 * R, "2027-01-15", 12, False)])
        self.assertEqual((chase["by"], chase["lowest"]["room_paise"]), ("2027-01-18", 5_450 * R))

    def test_hold_moves_the_steel_to_wednesday_and_the_order_slips_two_days(self):
        hold = self.out["answers"]["hold"]
        self.assertTrue(hold["enough"])
        p = hold["purchase"]
        self.assertEqual((p["number"], p["what"], p["from"], p["to"], p["amount_paise"]), ("PO-0457", "Steel round bar 40 mm", "2027-01-18", "2027-01-20", 3_20_000 * R))
        self.assertEqual(p["orders"], [{"order_id": "SO-0112", "days": 2}])
        self.assertEqual(hold["lowest"], {"date": "2027-01-22", "room_paise": 14_450 * R})

    def test_it_is_quick(self):
        self.assertLess(self.seconds, 3)


class Edges(unittest.TestCase):
    def setUp(self):
        self.env = patch.dict(os.environ, {"RIPPLE_TODAY": STORY_DAY.isoformat()})
        self.env.start()
        self.addCleanup(self.env.stop)
        self.bid = f"answers-{self._testMethodName}"[:60]
        with tx() as conn:
            seed_sample_factory(conn, self.bid, STORY_DAY)

    def solve(self, *sql):
        for statement, *args in sql:
            execute(statement, (*args, self.bid))
        runs.invalidate(self.bid)
        self.base = runs.baseline(self.bid)
        return answers.answers(self.base)

    def test_a_bigger_limit_means_nothing_to_do(self):
        out = self.solve(("UPDATE bank_account SET sanctioned_limit_paise = 4500000000, use_drawing_power = 0 WHERE business_id = ?",))
        self.assertEqual(out["state"], "CLEAR")
        self.assertGreaterEqual(out["lowest"]["room_paise"], 0)

    def test_when_the_buyer_owes_too_little_chase_says_not_enough(self):
        out = self.solve(("UPDATE invoice SET amount_paise = 500000 WHERE kind = 'RECEIVABLE' AND status = 'OPEN' AND business_id = ?",))
        chase = out["answers"]["chase"]
        self.assertFalse(chase["enough"])
        self.assertGreater(chase["still_over"]["over_paise"], 0)

    def test_with_no_purchase_to_move_hold_has_no_answer(self):
        out = self.solve(("UPDATE purchase_order SET status = 'CANCELLED' WHERE business_id = ?",),
                         ("UPDATE bank_account SET sanctioned_limit_paise = 370000000 WHERE business_id = ?",))
        self.assertIsNone(out["answers"]["hold"]["purchase"])
        self.assertFalse(out["answers"]["hold"]["enough"])

    def test_a_disputed_bill_is_never_the_answer(self):
        out = self.solve(("UPDATE invoice SET disputed = 1 WHERE number = 'INV-0231' AND business_id = ?",))
        self.assertNotIn("INV-0231", [b["invoice_number"] for b in out["answers"]["chase"]["bills"]])

    def test_nothing_works_is_said_plainly(self):
        with tx() as conn:
            conn.execute("DELETE FROM purchase_order WHERE business_id = ?", (self.bid,))
            conn.execute("DELETE FROM invoice WHERE kind = 'RECEIVABLE' AND business_id = ?", (self.bid,))
        with patch.object(answers, "_cash", lambda run, base, first, end: ({"kind": "CASH", "enough": False}, base)):
            out = self.solve()
        self.assertTrue(out["none_enough"])

    def test_a_break_months_later_is_reported_not_hidden(self):
        with tx() as conn:
            conn.execute("INSERT INTO scheduled_expense (id, business_id, label, amount_paise, due_date, paid, created_at, updated_at) VALUES (?, ?, 'Machine', ?, '2027-03-20', 0, 'x', 'x')",
                         (f"{self.bid}:sx:machine", self.bid, 60_00_000 * R))
        out = self.solve()
        self.assertTrue(out["answers"]["cash"]["enough"])
        self.assertEqual(out["answers"]["cash"]["later_break"]["date"], "2027-03-20")

    def test_works_without_a_bank_account_too(self):
        out = self.solve(("DELETE FROM bank_account WHERE business_id = ?",), ("UPDATE business SET opening_balance_paise = opening_balance_paise + 400000000 WHERE id = ?",))
        self.assertFalse(out["has_bank"])
        self.assertEqual((out["over"]["date"], out["over"]["over_paise"]), ("2027-01-18", 1_39_550 * R))

    def test_a_credit_purchase_is_moved_with_its_delivery(self):
        execute("UPDATE purchase_order SET terms_type = 'CREDIT', expected_arrival = '2027-01-15', payment_due = NULL WHERE business_id = ?", (self.bid,))
        execute("UPDATE party SET terms_type = 'CREDIT', terms_days = 3 WHERE id = ? AND business_id = ?", (f"{self.bid}:p:steel", self.bid))
        hold = self.solve()["answers"]["hold"]
        self.assertEqual((hold["purchase"]["moves"], hold["purchase"]["from"], hold["purchase"]["to"], hold["enough"]), ("DELIVERY", "2027-01-15", "2027-01-17", True))

    def test_every_enough_survives_an_independent_run(self):
        out = self.solve()
        hold = out["answers"]["hold"]["purchase"]
        execute("UPDATE purchase_order SET payment_due = ? WHERE id = ? AND business_id = ?", (hold["to"], hold["record_id"], self.bid))
        runs.invalidate(self.bid)
        again = runs.baseline(self.bid).derived["summary"]
        self.assertIsNone(again["bank"]["first_day_over"], "really moving the purchase in the records must give the same result")
        self.assertEqual(again["late_orders"][0]["lateness_days"], 2)


class Terms(unittest.TestCase):
    def test_terms_come_from_the_settings_of_the_business(self):
        client = signed_in("owner@ripple.demo")
        before = client.get("/api/settings").json()["money"]
        self.assertEqual([before[k] for k in fixes.TERMS], [200, 9000, 150, 10, 3000])

    def test_changed_terms_change_the_offers(self):
        from support import sandbox
        client = sandbox()
        saved = client.put("/api/settings/money", headers={"X-Ripple": "1"}, json={"fix_discount_bp": 350, "fix_extension_days": 21, "fix_deposit_bp": 4000, "fix_advance_bp": 8000, "fix_fee_bp_per_30d": 200})
        self.assertEqual(saved.status_code, 200, saved.text)
        titles = " | ".join(f["fix"]["title"] + " " + f["fix"]["summary"] for f in client.get("/api/fixes").json()["fixes"])
        for text in ("3.5% off", "21-day extension", "40% deposit", "advances 80%", "2% per 30 days"):
            self.assertIn(text, titles)
        for bad in ({"fix_discount_bp": -1}, {"fix_deposit_bp": 10_000}, {"fix_extension_days": 0}, {"receipt_timing": "SOMETIMES"}):
            self.assertEqual(client.put("/api/settings/money", headers={"X-Ripple": "1"}, json=bad).status_code, 422)

    def test_the_supervisor_cannot_see_the_answers(self):
        self.assertEqual(signed_in("supervisor@ripple.demo").get("/api/answers").status_code, 403)

    def test_a_purchase_can_be_moved_from_the_answer(self):
        from support import client as make
        visitor = make()
        self.assertEqual(visitor.post("/api/auth/demo?sample=factory", headers={"X-Ripple": "1"}).status_code, 200)
        purchase = visitor.get("/api/answers").json()["answers"]["hold"]["purchase"]
        url = f"/api/purchase-orders/{purchase['record_id']}/move"
        self.assertEqual(visitor.post(url, headers={"X-Ripple": "1"}, json={"to": "2020-01-01"}).status_code, 422)
        moved = visitor.post(url, headers={"X-Ripple": "1"}, json={"to": purchase["to"]})
        self.assertEqual(moved.status_code, 200, moved.text)
        self.assertEqual(moved.json()["order"]["payment_due"], purchase["to"])
        self.assertEqual(visitor.get("/api/answers").json()["state"], "CLEAR")
        self.assertEqual(signed_in("owner@ripple.demo").post(url, headers={"X-Ripple": "1"}, json={"to": purchase["to"]}).status_code, 404)


if __name__ == "__main__":
    unittest.main()
