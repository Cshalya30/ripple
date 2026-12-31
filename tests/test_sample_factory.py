"""The sample factory must give the website's figures out of the engine. Nothing here is hardcoded in the app; if this fails, one of them is wrong."""
from __future__ import annotations

import json
import os
import unittest
from datetime import date, timedelta
from pathlib import Path
from unittest.mock import patch

import support  # noqa: F401

from backend.app.core.db import tx
from backend.app.records.sample_factory import MATERIALS, OWED_TO_US, STORY_DAY, SUPPLIERS, WE_OWE, seed_sample_factory
from backend.app.services import bank, runs
from backend.app.simulation.schemas import Scenario

R = 100


def site_model():
    """The sum on the website, worked out from the website's own figures so the two cannot drift apart."""
    f = json.loads((Path(__file__).resolve().parents[1] / "site" / "web" / "src" / "data" / "factory.json").read_text(encoding="utf-8"))
    limit, lot, due, buy, start = (f[k] for k in ("limit", "lot", "due", "buy", "start"))
    other = {int(k): v for k, v in f["other"].items()}

    def used(amount, late, bought=buy):
        u, out = start, {}
        for d in range(11, 32):
            u += other.get(d, 0) + (lot if d == bought else 0)
            out[d] = u + (amount if due <= d < due + late else 0)
        return out
    return limit, used


class SampleFactory(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.env = patch.dict(os.environ, {"RIPPLE_TODAY": STORY_DAY.isoformat()})
        cls.env.start()
        with tx() as conn:
            seed_sample_factory(conn, "factory-test", STORY_DAY)
        cls.base = runs.baseline("factory-test")
        cls.limit, used = site_model()
        cls.used = staticmethod(used)

    @classmethod
    def tearDownClass(cls):
        cls.env.stop()

    def variant(self, *changes, snapshot=None):
        return runs.run_variant(self.base.built, snapshot or self.base.built.snapshot, Scenario(scenario_id="t", changes=list(changes)), 0)

    def test_buy_is_1_39_550_over_on_monday_18_january(self):
        b = self.base.derived["summary"]["bank"]
        self.assertEqual(b["used_now_paise"], 36_66_000 * R)
        self.assertEqual(b["usable_limit_paise"], 40_00_000 * R)
        self.assertEqual((b["first_day_over"]["date"], b["first_day_over"]["over_paise"]), ("2027-01-18", 1_39_550 * R))
        self.assertEqual(date(2027, 1, 18).strftime("%A"), "Monday")

    def test_wait_buys_on_the_20th_and_sends_the_order_2_days_late(self):
        steel = next(e for e in self.base.result.event_results if e.id == "po-0457-pay")
        self.assertEqual(steel.actual_execution_date, date(2027, 1, 20))
        order = next(o for o in self.base.result.order_results if o.order_id == "SO-0112")
        self.assertEqual(order.delivery_lateness_days, 2)

    def test_paid_by_the_18th_leaves_5_450_and_nothing_slips(self):
        result, derived = self.variant({"type": "MOVE_RECEIPT_DATE", "event_id": "receipt-inv-0231", "new_earliest_date": "2027-01-18", "assumption": "t"})
        self.assertIsNone(derived["summary"]["bank"]["first_day_over"])
        self.assertEqual(derived["series"][4]["room_paise"], 5_450 * R)
        self.assertEqual(next(o for o in result.order_results if o.order_id == "SO-0112").delivery_lateness_days, 0)

    def test_every_day_matches_the_website_until_the_bank_charges_interest(self):
        site = self.used(1_45_000, 12)
        for d in range(14, 31):
            point = self.base.derived["series"][d - 14]
            # In the app the unpaid steel stays due until it is paid on the 20th; the site draws the same line for "buy on the 18th".
            self.assertEqual(self.limit * R - point["room_paise"], site[d] * R, f"{d} January")

    def test_the_draft_statement_from_the_books_matches_the_website_sheet(self):
        figures = bank.books_figures("factory-test", STORY_DAY, 90)
        self.assertEqual([figures[k] for k in bank.FIGURES], [28_00_000 * R, 8_00_000 * R, 45_00_000 * R, 1_20_000 * R])
        self.assertEqual(bank.drawing_power(28_00_000 * R, 8_00_000 * R, 45_00_000 * R, 2500, 4000)["drawing_power_paise"], 42_00_000 * R)

    def test_after_january_the_limit_holds(self):
        self.assertLessEqual(self.base.derived["summary"]["bank"]["days_over"], 2)

    def test_ask_ripple_gives_the_same_answer_as_today(self):
        from backend.app.services import munim
        for lang, name in (("en", "Chase"), ("kn", "ವಸೂಲಿ"), ("hi", "वसूली")):
            for question in {"en": ("When does my limit break?", "What are my ways out?"), "kn": ("ಬ್ಯಾಂಕ್ ಮಿತಿ ಯಾವಾಗ ಮೀರುತ್ತದೆ?", "ಏನು ಪರಿಹಾರ?"), "hi": ("बैंक लिमिट कब टूटेगी?", "क्या उपाय हैं?")}[lang]:
                said = munim.fallback(munim.Context("factory-test", self.base, lang, "OWNER"), question, "TEST")
                self.assertIn("₹1,39,550", said["reply"], question)
                self.assertIn("₹1,45,000", said["reply"], question)
                self.assertIn(name, said["reply"], question)
                self.assertEqual(munim.grounding(said["reply"], json.dumps([t["result"] for t in said["tools"]], ensure_ascii=False)), [])
        power = munim.fallback(munim.Context("factory-test", self.base, "en", "OWNER"), "What is my drawing power?", "TEST")
        self.assertIn("Drawing power is ₹42,00,000", power["reply"])
        hidden = munim.fallback(munim.Context("factory-test", self.base, "en", "SUPERVISOR"), "When does my limit break?", "TEST")
        self.assertNotIn("₹", hidden["reply"])

    def test_stock_is_not_called_slow_without_a_record_of_its_use(self):
        from backend.app.services.inventory import inventory_rows
        found = inventory_rows("factory-test", self.base)
        self.assertEqual({m["status"] for m in found["materials"]} - {"SHORT", "OK", "UNUSED", "REORDER"}, set())
        self.assertEqual(found["summary"]["slow_value_paise"], 0)

    def test_everything_is_marked_as_a_sample(self):
        row = runs.business_row("factory-test")
        self.assertEqual((row["name"], row["is_sample"]), ("Sample factory", 1))

    def test_buyer_a_is_timed_by_habit_and_the_note_says_so(self):
        event = next(e for e in self.base.built.snapshot.events if e.id == "receipt-inv-0231")
        self.assertEqual(event.earliest_date, STORY_DAY + timedelta(days=13))
        self.assertIn("usually pays 12 days late", json.dumps(event.assumptions))

    def test_the_three_report_rows_on_the_website_are_rows_in_the_sample_books(self):
        site = json.loads((Path(__file__).resolve().parents[1] / "site" / "web" / "src" / "data" / "factory.json").read_text(encoding="utf-8"))
        owed, owe, stock = site["reports"]
        inv = next(b for b in OWED_TO_US if b[0] == owed["row"].split("bill ")[1])
        self.assertEqual((owed["row"].split(",")[0], owed["amount"], owed["day"]), (f"Buyer {inv[1].upper()}", inv[2], STORY_DAY.day + inv[4]))
        bill = next(b for b in WE_OWE if b[0] == owe["row"].split("bill ")[1])
        supplier = next(s[1] for s in SUPPLIERS if s[0] == bill[1])
        self.assertEqual((owe["row"].split(",")[0], owe["amount"], owe["day"]), (supplier, bill[2], STORY_DAY.day + bill[4]))
        name, qty = stock["row"].rsplit(", ", 1)[0], int(stock["row"].rsplit(", ", 1)[1].removesuffix(" kg").replace(",", ""))
        steel = next(m for m in MATERIALS if m[2] == name)
        self.assertEqual((steel[8], stock["amount"]), (qty, steel[7] * steel[8]))

    def test_waiting_works_because_2_10_000_comes_in_on_20_january(self):
        site = json.loads((Path(__file__).resolve().parents[1] / "site" / "web" / "src" / "data" / "factory.json").read_text(encoding="utf-8"))
        due_that_day = sum(b[2] for b in OWED_TO_US if STORY_DAY.day + b[4] == 20)
        self.assertEqual((due_that_day, -site["other"]["20"]), (2_10_000, 2_10_000))

    def test_the_12_months_on_the_website_start_from_the_sample_books(self):
        from backend.app.services import ask_bank
        site = json.loads((Path(__file__).resolve().parents[1] / "site" / "web" / "src" / "data" / "factory.json").read_text(encoding="utf-8"))["year"]
        check = json.loads((Path(__file__).resolve().parent / "site_year.json").read_text(encoding="utf-8"))
        now = ask_bank.start("factory-test")
        self.assertEqual({k: site[k] * R for k in ("sales", "stock", "debtors", "suppliers", "used")},
                         {k: now[f"{v}_paise"] for k, v in (("sales", "sales_month"), ("stock", "stock"), ("debtors", "debtors"), ("suppliers", "suppliers"), ("used", "used"))})
        self.assertEqual((site["from"], site["bills"], check["habit"]), (now["as_of"][:7], now["bills"], {"buyers": now["buyer_days"], "stock": now["stock_days"]}))
        # What the website's own sum gives (frontend/src/lib/site.test.ts checks that side against the same file).
        for guess, months in check["plans"]:
            plan = ask_bank.plan("factory-test", guess[0], guess[1], guess[2])
            self.assertEqual([m["bank_paise"] for m in plan["months"]], [m * R for m in months], guess)


if __name__ == "__main__":
    unittest.main()
