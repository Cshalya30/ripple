"""The morning message: what it says, when it is written, and that nothing is ever sent."""
from __future__ import annotations

import os
import re
import unittest
from unittest.mock import patch
from urllib.parse import unquote

import support  # noqa: F401
from support import sandbox, signed_in

from backend.app.core.db import execute, query, query_one, tx
from backend.app.records.sample_factory import STORY_DAY, seed_sample_factory
from backend.app.services import morning, runs

BUSINESS = "morning-test"


class Story(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.env = patch.dict(os.environ, {"RIPPLE_TODAY": STORY_DAY.isoformat()})
        cls.env.start()
        with tx() as conn:
            seed_sample_factory(conn, BUSINESS, STORY_DAY)

    @classmethod
    def tearDownClass(cls):
        execute("DELETE FROM morning_message WHERE business_id = ?", (BUSINESS,))
        cls.env.stop()

    def setUp(self):
        morning.stop()  # an earlier test may have left the app running, and its own clock would write the message during this one
        execute("DELETE FROM morning_message")

    def test_the_message_says_what_the_website_says(self):
        said = morning.write(BUSINESS)["texts"]
        self.assertEqual(said["en"]["lead"], "Good morning. On Monday 18 January you will be ₹1,39,550 over your bank limit.")
        self.assertEqual([w["line"] for w in said["en"]["ways"]], [
            "Arrange ₹1,39,550 by Monday 18 January.",
            "Call Buyer A today. They owe ₹1,45,000 and usually pay 12 days late.",
            "Buy the steel round bar 40 mm on Wednesday 20 January. Order SO-0112 leaves 2 days later."])
        self.assertEqual(said["en"]["end"], "Any one of these is enough.")
        self.assertIn("ಜನವರಿ 18, ಸೋಮವಾರ", said["kn"]["lead"])
        self.assertIn("सोमवार 18 जनवरी", said["hi"]["lead"])
        for lang in morning.LANGUAGES:
            self.assertIn("₹1,39,550", said[lang]["lead"])
            self.assertEqual(unquote(said[lang]["whatsapp"].split("text=")[1]), said[lang]["text"])

    def test_it_is_written_once_at_the_chosen_time(self):
        self.assertEqual(morning.run_due("06:57"), 0)
        self.assertGreaterEqual(morning.run_due("06:58"), 1)
        self.assertIsNotNone(morning.saved(BUSINESS))
        self.assertEqual(morning.run_due("06:59"), 0, "the same day is never written twice by the clock")

    def test_a_late_start_catches_up_and_off_means_off(self):
        execute("UPDATE business SET morning_enabled = 0 WHERE id = ?", (BUSINESS,))
        try:
            morning.run_due("23:59")
            self.assertIsNone(morning.saved(BUSINESS))
        finally:
            execute("UPDATE business SET morning_enabled = 1 WHERE id = ?", (BUSINESS,))
        morning.run_due("23:59")
        self.assertIsNotNone(morning.saved(BUSINESS))

    def test_one_broken_business_does_not_stop_the_rest(self):
        real = runs.baseline

        def broken(business_id, *args):
            if business_id != BUSINESS:
                raise ValueError("bad records")
            return real(business_id, *args)
        with tx() as conn:
            seed_sample_factory(conn, "a-broken-one", STORY_DAY)
        with patch.object(runs, "baseline", broken), self.assertLogs("ripple", "ERROR"):
            self.assertEqual(morning.run_due("06:58"), 1)
        self.assertIsNotNone(morning.saved(BUSINESS))

    def test_it_says_when_the_records_changed_after_it_was_written(self):
        self.assertFalse(morning.write(BUSINESS)["out_of_date"])
        execute("UPDATE business SET data_version = data_version + 1 WHERE id = ?", (BUSINESS,))
        self.assertTrue(morning.saved(BUSINESS)["out_of_date"])
        self.assertFalse(morning.write(BUSINESS)["out_of_date"])
        self.assertEqual(len(query("SELECT id FROM morning_message WHERE business_id = ?", (BUSINESS,))), 1)


class Wording(unittest.TestCase):
    def found(self, **enough):
        view = {"lowest": {"date": "2027-01-20", "room_paise": 0}, "later_break": None}
        bill = {"party_name": "Rao Metals", "not_due_yet": False, "days_late": 0, "due_date": "2027-01-15"}
        other = bill | {"party_name": "Sharma Tools"}
        return {"has_bank": True, "state": "OVER", "over": {"day": 0, "date": "2027-01-14", "over_paise": 5_000_00}, "answers": {
            "cash": view | {"kind": "CASH", "enough": enough.get("cash", False), "amount_paise": 5_000_00, "by": "2027-01-14"},
            "chase": view | {"kind": "CHASE", "enough": enough.get("chase", False), "amount_paise": 9_000_00, "by": "2027-01-14", "bills": enough.get("bills", [bill, other])},
            "hold": view | {"kind": "HOLD", "enough": enough.get("hold", False), "purchase": {"what": None, "number": "PO-7", "moves": "DELIVERY", "to": "2027-01-20", "orders": []}}}}

    def test_only_proved_answers_are_offered(self):
        for lang in morning.LANGUAGES:
            none = morning.compose(self.found(), lang)
            self.assertEqual(none["ways"], [])
            self.assertIn("CA", none["end"])
            self.assertEqual(len(morning.compose(self.found(cash=True, hold=True), lang)["ways"]), 2)

    def test_every_sentence_exists_in_every_language_with_the_same_blanks(self):
        blanks = lambda s: sorted(set(re.findall(r"{(\w+)}", s)))  # noqa: E731
        for lang in ("kn", "hi"):
            self.assertEqual(morning.SAY[lang].keys(), morning.SAY["en"].keys())
            for key, text in morning.SAY["en"].items():
                self.assertEqual(blanks(morning.SAY[lang][key]), blanks(text), (lang, key))

    def test_two_buyers_and_a_quiet_forecast(self):
        self.assertIn("Call Rao Metals and Sharma Tools today.", morning.compose(self.found(chase=True), "en")["text"])
        quiet = {"has_bank": False, "state": "CLEAR", "checked_until": "2027-03-01", "lowest": {"date": "2027-02-01", "room_paise": 100}}
        self.assertTrue(morning.compose(quiet, "en")["lead"].startswith("Good morning. Your money lasts until Monday 1 March"))


class Routes(unittest.TestCase):
    def test_read_write_and_choose_the_time(self):
        c = sandbox()
        self.assertEqual(c.get("/api/morning").json(), {"time": "06:58", "enabled": True, "message": None})
        self.assertEqual(set(c.post("/api/morning/run").json()["message"]["texts"]), {"en", "kn", "hi"})
        self.assertEqual(c.put("/api/morning", json={"time": "07:30", "enabled": False}).json()["time"], "07:30")
        for bad in ("7:30a", "24:00", "07:60"):
            self.assertEqual(c.put("/api/morning", json={"time": bad}).json()["error"]["code"], "BAD_TIME")

    def test_the_time_does_not_touch_the_records(self):
        c = sandbox()
        business = c.get("/api/me").json()["business"]["id"] if "id" in c.get("/api/me").json()["business"] else None
        before = query("SELECT id, data_version FROM business ORDER BY id")
        c.put("/api/morning", json={"time": "08:00"})
        self.assertEqual(before, query("SELECT id, data_version FROM business ORDER BY id"), business)

    def test_who_may(self):
        self.assertEqual(signed_in("supervisor@ripple.demo").get("/api/morning").status_code, 403)
        self.assertEqual(signed_in("owner@ripple.demo").put("/api/morning", json={"time": "08:00"}).status_code, 403)
        self.assertIsNotNone(query_one("SELECT 1 AS x"))


if __name__ == "__main__":
    unittest.main()
