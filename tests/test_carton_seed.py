"""The carton demo (DEMO_SEED=carton) and the DEMO_SEED switch. PROMPT 04."""
import json
import os
import re
import unittest
from unittest import mock

import support  # noqa: F401  (sets env before the app is imported)

from backend.app.core.auth import SHARED_DEMO_BUSINESS
from backend.app.core.db import query, query_one, today, tx
from backend.app.records import seed
from backend.app.services import demo, runs, views

TEXTILE = re.compile(r"\b(yarns?|silks?|zari|sarees?|boutiques?|fabrics?|dyes?|dyeing|cotton|garments?|mahalakshmi|kaveri)\b", re.I)


class CartonSeedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bid = "carton-test"
        with mock.patch.dict(os.environ, {"DEMO_SEED": "carton"}):
            with tx() as conn:
                seed.seed_business(conn, cls.bid, today())
        cls.base = runs.baseline(cls.bid)

    def test_business_is_a_peenya_box_unit(self):
        business = query_one("SELECT name, address, owner_name FROM business WHERE id = ?", (self.bid,))
        self.assertEqual(business["name"], "Tunga Box & Board")
        self.assertIn("Peenya", business["address"])
        materials = [m["name"] for m in query("SELECT name FROM material WHERE business_id = ?", (self.bid,))]
        self.assertTrue(any("GSM" in m and "BF" in m for m in materials))
        products = query("SELECT name, variant_json FROM product WHERE business_id = ?", (self.bid,))
        self.assertEqual({json.loads(p["variant_json"])["ply"] for p in products}, {"3", "5"})
        self.assertEqual(query_one("SELECT COUNT(*) AS c FROM party WHERE business_id = ? AND kind = 'CUSTOMER'", (self.bid,))["c"], 8)

    def test_no_textile_words_in_any_record(self):
        texts = []
        for table, cols in {"business": "name, address", "party": "name, description, tags_json, notes_json",
                            "material": "name", "product": "name, variant_json", "invoice": "description",
                            "recurring_expense": "label", "credit_facility": "label", "txn": "details",
                            "stock_movement": "note"}.items():
            key = "id" if table == "business" else "business_id"
            for row in query(f"SELECT {cols} FROM {table} WHERE {key} = ?", (self.bid,)):
                texts.extend(str(v) for v in dict(row).values() if v is not None)
        self.assertGreater(len(texts), 100)
        hits = [t for t in texts if TEXTILE.search(t)]
        self.assertEqual(hits, [])

    def test_today_tells_the_box_trade_chain(self):
        summary = self.base.derived["summary"]
        short = summary["first_shortfall"]
        self.assertEqual((short["day"], short["date"]), (34, "2026-11-17"))
        self.assertEqual(short["shortfall_paise"], 3_46_800_00)
        self.assertEqual([b["event_id"] for b in short["blockers"]], ["pay-hkm-2207"])
        dip = views.why_the_dip(self.base)
        self.assertEqual([(d["kind"], d["title"]) for d in dip[:2]],
                         [("BLOCKED_PAYMENT", "Hemavathi Kraft Mill due D34"), ("LATE_RECEIPT", "Nisarga Consumer Distributors")])
        events = views.cached_views(self.base)
        start = next(e for e in events if e["type"] == "PRODUCTION_START" and "SO-0109" in e["label"])
        self.assertEqual([w["code"] for w in start["waits"]], ["INSUFFICIENT_INVENTORY"])
        delivery = next(e for e in events if e["type"] == "DELIVERY" and "SO-0109" in e["label"])
        self.assertEqual(delivery["lateness_days"], 7)

    def test_cash_is_the_room_left_on_the_cash_credit(self):
        self.assertEqual(self.base.derived["summary"]["opening_cash_paise"], (1_50_00_000 - 1_24_50_000) * 100)


class DemoSeedSwitchTests(unittest.TestCase):
    def test_default_is_the_legacy_demo(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("DEMO_SEED", None)
            self.assertEqual(seed.current(), "legacy_textile")
            self.assertEqual(seed.business_name(), "Mahalakshmi Fabrics")

    def test_unknown_dataset_is_refused(self):
        with mock.patch.dict(os.environ, {"DEMO_SEED": "textiles"}):
            with self.assertRaises(RuntimeError):
                seed.current()

    def test_people_follow_the_dataset(self):
        with mock.patch.dict(os.environ, {"DEMO_SEED": "carton"}):
            self.assertEqual(seed.people()["OWNER"], "Suresh Hegde")

    def test_shared_demo_switches_when_the_dataset_changes(self):
        demo.ensure_seeded()
        self.assertEqual(query_one("SELECT name FROM business WHERE id = ?", (SHARED_DEMO_BUSINESS,))["name"], "Mahalakshmi Fabrics")
        try:
            with mock.patch.dict(os.environ, {"DEMO_SEED": "carton"}):
                self.assertTrue(demo.ensure_seeded())
                self.assertEqual(query_one("SELECT name FROM business WHERE id = ?", (SHARED_DEMO_BUSINESS,))["name"], "Tunga Box & Board")
                self.assertFalse(demo.ensure_seeded())
        finally:
            demo.ensure_seeded()  # back to the legacy demo for the rest of the suite
        self.assertEqual(query_one("SELECT name FROM business WHERE id = ?", (SHARED_DEMO_BUSINESS,))["name"], "Mahalakshmi Fabrics")


if __name__ == "__main__":
    unittest.main()
