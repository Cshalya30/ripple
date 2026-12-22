"""Every screen must tell the same story about the same books. These hold the faults the founder found on 22 December 2026:

1. the bank chart said "if every bill is paid on time" and drew buyers paying late;
2. Today, "Do today" and Ask Ripple named different buyers to chase for the limit;
3. the chance of a shortfall was 68%, 69% and 72% for the same data;
4. "Ways to fix it" listed options that do not fix it, and a discount for paying early on a bill 88 days late.
"""
from __future__ import annotations

import os
import re
import time
import unittest
from datetime import date
from unittest.mock import patch

import support

from backend.app.records.sample_factory import STORY_DAY
from backend.app.services import risk

R = 100
DAY_SHAPE = re.compile(r"\bD\d{1,3}\b|\bP(10|50|90)\b|\bengine\b|\bschema\b|\bseed\b|\bsnapshot\b", re.I)


def factory():
    c = support.client()
    c.__enter__()
    response = c.post("/api/auth/demo?sample=factory")
    assert response.status_code == 200, response.text
    return c


def ready(call, what, tries: int = 300):
    for _ in range(tries):
        data = call()
        if what(data):
            return data
        time.sleep(0.1)
    raise AssertionError("the risk run did not finish")


class OneStory(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.env = patch.dict(os.environ, {"RIPPLE_TODAY": STORY_DAY.isoformat(), "RISK_SAMPLES": "200"})
        cls.env.start()
        cls.laptop, cls.phone = factory(), factory()  # two people, two separate copies of the same books
        for c in (cls.laptop, cls.phone):
            ready(lambda c=c: c.get("/api/today").json(), lambda d: d["risk"]["status"] == "READY")

    @classmethod
    def tearDownClass(cls):
        cls.laptop.__exit__(None, None, None)
        cls.phone.__exit__(None, None, None)
        cls.env.stop()

    # ---- 1. the chart and its label
    def test_paid_on_time_leaves_5_450_on_18_january(self):
        bank = self.laptop.get("/api/bank").json()
        on_time = {d["date"]: d for d in bank["days_on_time"]}
        self.assertEqual(on_time["2027-01-18"]["room_paise"], 5_450 * R)
        self.assertTrue(all(d["room_paise"] >= 0 for d in bank["days_on_time"][:31]))

    def test_the_usual_habit_line_is_the_one_that_goes_1_39_550_over(self):
        bank = self.laptop.get("/api/bank").json()
        usual = {d["date"]: d for d in bank["days"]}
        self.assertEqual(usual["2027-01-18"]["room_paise"], -1_39_550 * R)
        self.assertEqual(bank["forecast"]["first_day_over"]["date"], "2027-01-18")

    # ---- 2. one buyer to chase
    def test_today_do_today_and_ask_ripple_name_the_same_buyer(self):
        chase = self.laptop.get("/api/answers").json()["answers"]["chase"]
        self.assertTrue(chase["enough"])
        self.assertEqual([b["party_name"] for b in chase["bills"]], ["Buyer A"])
        do_today = self.laptop.get("/api/today").json()["do_today"]
        first = do_today[0]
        self.assertEqual((first["kind"], first["party_name"], first["for_limit"], first["need_by"]), ("CHASE", "Buyer A", True, "2027-01-18"))
        for question in ("Who should I chase?", "who to chase today"):
            reply = self.laptop.post("/api/assistant/chat", json={"message": question}).json()["reply"]
            lines = [line for line in reply.splitlines() if "Buyer" in line]
            self.assertIn("Chase Buyer A for ₹1,45,000", lines[0], reply)

    def test_buyer_d_is_shown_apart_as_not_enough_on_its_own(self):
        answers = self.laptop.get("/api/answers").json()
        self.assertEqual([(o["party_name"], o["amount_paise"], o["enough"]) for o in answers["overdue"]], [("Buyer D", 1_20_000 * R, False)])
        row = next(a for a in self.laptop.get("/api/today").json()["do_today"] if a["party_name"] == "Buyer D")
        self.assertEqual((row["for_limit"], row["enough"]), (False, False))
        reply = self.laptop.post("/api/assistant/chat", json={"message": "Who should I chase?"}).json()["reply"]
        self.assertIn("Overdue, but not enough on its own: Buyer D", reply)

    # ---- 3. one percentage
    def test_two_copies_of_the_same_books_give_the_same_risk(self):
        a, b = (c.get("/api/risk/forecast").json() for c in (self.laptop, self.phone))
        self.assertEqual(a["status"], "READY")
        self.assertEqual(a["shortfall_chance"], b["shortfall_chance"])
        self.assertEqual([(d["name"], d["share"]) for d in a["drivers"]], [(d["name"], d["share"]) for d in b["drivers"]])
        self.assertEqual(a["fan"], b["fan"])

    def test_every_screen_shows_that_one_percentage(self):
        for c in (self.laptop, self.phone):
            chance = c.get("/api/risk/forecast").json()["shortfall_chance"]["30"]
            self.assertAlmostEqual(chance * 100, round(chance * 100), places=9)  # already whole, so no screen can round it its own way
            shown = f"{round(chance * 100)}%"
            today = c.get("/api/today").json()
            self.assertEqual(today["risk"]["shortfall_chance"]["30"], chance)
            self.assertIn(shown, " ".join(today["guard"]["verdict"]["reasons"]))
            guard = c.get("/api/guard").json()
            self.assertEqual(guard["risk"]["shortfall_chance"]["30"], chance)
            words = " ".join(guard["verdict"]["reasons"])
            self.assertIn(shown, words)
            self.assertEqual({m for m in re.findall(r"\d+%", words)}, {shown})
            alerts = [a for a in c.get("/api/alerts").json()["alerts"] if a["kind"] == "RISK"]
            self.assertTrue(all(a["chance"] == chance for a in alerts))
            reply = c.post("/api/assistant/chat", json={"message": "what is the risk"}).json()["reply"]
            self.assertIn(f"within 30 days {shown}", reply)

    def test_a_half_is_rounded_once_and_up(self):
        self.assertEqual(risk.whole_percent(137, 200), 0.69)  # 68.5%: Python's round() said 68 and the browser said 69
        self.assertEqual(risk.whole_percent(0, 200), 0.0)
        self.assertEqual(risk.whole_percent(200, 200), 1.0)

    # ---- 4. ways to fix it
    def test_only_ways_that_stay_inside_the_limit_are_called_a_fix(self):
        rows = self.laptop.get("/api/fixes").json()["fixes"]
        self.assertTrue(rows)
        for row in rows:
            over = row["first_shortfall_after"] is not None and row["first_shortfall_after"]["date"] <= row["checked_until"]
            self.assertEqual(row["enough"], not over, row["fix"]["title"])
        self.assertEqual([r["enough"] for r in rows], sorted((r["enough"] for r in rows), reverse=True))  # the ones that work come first

    def test_no_early_payment_discount_on_a_bill_already_due(self):
        rows = [r for r in self.laptop.get("/api/fixes").json()["fixes"] if r["fix"]["kind"] == "EARLY_DISCOUNT"]
        self.assertTrue(rows)
        for row in rows:
            self.assertNotEqual(row["fix"]["party_name"], "Buyer D")
            party = self.laptop.get(f"/api/parties/{row['fix']['party_id']}").json()
            bill = next(i for i in party["open_items"] if i["id"] == row["fix"]["message"]["invoice_id"])
            self.assertGreater(bill["due_date"], row["fix"]["params"]["date"])

    def test_the_discount_message_is_refused_for_an_overdue_bill(self):
        late = next(a for a in self.laptop.get("/api/today").json()["do_today"] if a["party_name"] == "Buyer D")
        response = self.laptop.post("/api/messages/draft", json={"intent": "early_discount", "party_id": late["party_id"], "invoice_id": late["invoice_id"]})
        self.assertEqual((response.status_code, response.json()["error"]["code"]), (422, "BILL_ALREADY_DUE"))

    # ---- 5 and 7. why waiting works, and plain words
    def test_hold_says_which_money_comes_in(self):
        hold = self.laptop.get("/api/answers").json()["answers"]["hold"]
        self.assertTrue(hold["enough"])
        money = hold["purchase"]["money_in"]
        self.assertEqual([(m["amount_paise"], m["date"]) for m in money], [(2_10_000 * R, "2027-01-20")])

    def test_answers_and_reasons_use_dates_not_day_numbers(self):
        texts = [self.laptop.post("/api/assistant/chat", json={"message": q}).json()["reply"] for q in
                 ("Who should I chase?", "why is there a dip", "ways to fix it", "what is the risk", "how much can I safely spend", "help")]
        guard = self.laptop.get("/api/guard").json()
        texts += [guard["verdict"]["headline"], *guard["verdict"]["reasons"], *(c[k] for c in guard["finance"]["checks"] for k in ("detail", "title"))]
        for row in self.laptop.get("/api/fixes").json()["fixes"]:
            texts += [row["fix"]["title"], row["fix"]["summary"], *row["snapshot_edits"]]
        for text in texts:
            self.assertIsNone(DAY_SHAPE.search(text), text)


if __name__ == "__main__":
    unittest.main()
