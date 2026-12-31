"""Ready to ask the bank: a 12-month sum of its own, from the records and the owner's guesses."""
from __future__ import annotations

import os
import unittest
from unittest.mock import patch

import support  # noqa: F401
from support import client

from backend.app.core.db import execute
from backend.app.records.sample_factory import STORY_DAY
from backend.app.records.tally import parse_tally
from backend.app.records.tally_samples import sample_file

R = 100


class AskBank(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.env = patch.dict(os.environ, {"RIPPLE_TODAY": STORY_DAY.isoformat()})
        cls.env.start()
        cls.c = client()
        cls.c.headers["X-Ripple"] = "1"
        cls.me = cls.c.post("/api/auth/demo?sample=factory").json()

    @classmethod
    def tearDownClass(cls):
        cls.env.stop()

    def ask(self, **guess):
        return self.c.get("/api/bank/ask", params=guess).json()

    def test_nothing_changed_is_today_again(self):
        p = self.ask()
        self.assertEqual({m["bank_paise"] for m in p["months"]}, {36_66_000 * R})
        self.assertIsNone(p["first_over"])
        self.assertEqual((len(p["months"]), p["months"][0]["month"], p["months"][-1]["month"]), (12, "2027-02", "2028-01"))

    def test_growth_needs_more_bank_money_and_names_the_month(self):
        p = self.ask(growth_pct=20)
        # 66,20,000 tied up now, 20% more after a year, less the owner's 29,54,000
        self.assertEqual(p["months"][-1]["bank_paise"], (66_20_000 * 12 // 10 - 29_54_000) * R)
        self.assertEqual((p["first_over"], p["more_paise"]), ("2027-05", 9_90_000 * R))
        for m in p["months"]:
            self.assertEqual(m["bank_paise"], m["stock_paise"] + m["debtors_paise"] - m["suppliers_paise"] - p["now"]["own_paise"])

    def test_buyers_paying_sooner_needs_less(self):
        slow, fast = self.ask(growth_pct=20), self.ask(growth_pct=20, buyer_days=60)
        self.assertLess(fast["most"]["bank_paise"], slow["most"]["bank_paise"])

    def test_it_leaves_the_daily_forecast_alone(self):
        before = self.c.get("/api/bank").json()["days"]
        self.ask(growth_pct=100, buyer_days=200)
        self.assertEqual(before, self.c.get("/api/bank").json()["days"])

    def test_the_pack_is_a_pdf_and_wild_guesses_are_refused(self):
        got = self.c.get("/api/bank/ask/file.pdf", params={"growth_pct": 20})
        self.assertEqual((got.status_code, got.content[:4]), (200, b"%PDF"))
        self.assertEqual(self.c.get("/api/bank/ask", params={"growth_pct": 900}).status_code, 422)

    def test_no_sales_says_so(self):
        c = client()
        c.headers["X-Ripple"] = "1"
        c.post("/api/auth/demo?sample=factory-empty")
        execute("DELETE FROM invoice WHERE kind = 'RECEIVABLE' AND business_id = (SELECT business_id FROM user WHERE id = ?)", (c.get("/api/me").json()["user"]["id"],))
        self.assertEqual(c.get("/api/bank/ask").json()["status"], "NO_SALES")
        self.assertEqual(c.get("/api/bank/ask/file.pdf").status_code, 409)


class Columns(unittest.TestCase):
    def test_every_heading_is_listed_with_what_it_was_read_as(self):
        for name, report, fields in (("bills-receivable.xlsx", "RECEIVABLE", {"date", "ref", "party", "amount", "due"}), ("stock-summary.xlsx", "STOCK", {"name", "quantity", "value"}), ("bills-payable.xml", "PAYABLE", {"date", "ref", "party", "amount", "due"})):
            columns = parse_tally(report, sample_file(name, STORY_DAY)).columns
            self.assertEqual({c["field"] for c in columns} - {None}, fields, name)

    def test_the_owner_can_match_a_column_or_leave_it_out(self):
        data = sample_file("bills-receivable.xlsx", STORY_DAY)
        plain = parse_tally("RECEIVABLE", data)
        due = next(c["index"] for c in plain.columns if c["field"] == "due")
        without = parse_tally("RECEIVABLE", data, {due: ""})
        self.assertTrue(all(r["no_due_date"] for r in without.rows))
        self.assertEqual(parse_tally("RECEIVABLE", data, {due: "due"}).rows, plain.rows)


if __name__ == "__main__":
    unittest.main()
