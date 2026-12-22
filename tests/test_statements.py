"""The CA's desk: drafts from the books, drawing power after every change, the files, and who may open what."""
from __future__ import annotations

import io
import os
import unittest
from unittest.mock import patch

import support  # noqa: F401
from openpyxl import load_workbook
from support import client, sandbox, signed_in

from backend.app.core.db import execute, query_one, tx
from backend.app.records.sample_factory import STORY_DAY, seed_sample_factory
from backend.app.services import bank, runs, statement_files, statements

R = 100
B = "statement-test"


def fresh(**kwargs):
    c = client()
    c.headers["X-Ripple"] = "1"
    return c


def demo(sample):
    c = fresh()
    answer = c.post(f"/api/auth/demo?sample={sample}")
    assert answer.status_code == 200, answer.text
    return c


class OnTheStoryDay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.env = patch.dict(os.environ, {"RIPPLE_TODAY": STORY_DAY.isoformat()})
        cls.env.start()

    @classmethod
    def tearDownClass(cls):
        cls.env.stop()


class Drafting(OnTheStoryDay):
    def setUp(self):
        execute("DELETE FROM stock_statement WHERE business_id = ?", (B,))
        if query_one("SELECT id FROM business WHERE id = ?", (B,)) is None:
            with tx() as conn:
                seed_sample_factory(conn, B, STORY_DAY)
            execute("DELETE FROM stock_statement WHERE business_id = ?", (B,))

    def test_a_draft_starts_from_the_books_and_adds_up(self):
        s = statements.start(B, "2027-01")
        self.assertEqual((s["as_of"], s["status"]), ("2027-01-14", "DRAFT"))
        self.assertEqual(s["stock_paise"], 28_00_000 * R)
        self.assertEqual(s["unpaid_suppliers_paise"], 8_00_000 * R)
        self.assertEqual(s["debtors_paise"], 45_00_000 * R)
        self.assertEqual(s["debtors_old_paise"], 1_20_000 * R)
        self.assertEqual(s["drawing_power_paise"], 42_00_000 * R)
        for total, lines, key in [("stock_paise", "stock", "value_paise"), ("unpaid_suppliers_paise", "suppliers", "amount_paise"), ("debtors_paise", "debtors", "amount_paise")]:
            self.assertEqual(s[total], sum(x[key] for x in s["lines"][lines]))
        self.assertEqual(statements.start(B, "2027-01"), s, "a second start returns the same draft")

    def test_every_change_works_the_drawing_power_out_again(self):
        statements.start(B, "2027-01")
        s = statements.change(B, "2027-01", {"stock_paise": 14_00_000 * R, "stock_margin_bps": 3_000})
        self.assertEqual(s["from_stock_paise"], 4_20_000 * R)
        self.assertEqual(s["drawing_power_paise"], 31_20_000 * R)
        self.assertEqual(s["changed"], ["stock_paise"])
        self.assertEqual(s["books"]["stock_paise"], 28_00_000 * R)
        self.assertEqual(s["above_power_paise"], 5_46_000 * R)
        self.assertEqual(statements.reread(B, "2027-01")["changed"], [])

    def test_a_shorter_age_limit_moves_whole_bills(self):
        statements.start(B, "2027-01")
        s = statements.change(B, "2027-01", {"debtor_age_days": 30})
        self.assertEqual(s["debtors_paise"] + s["debtors_old_paise"], 46_20_000 * R)
        self.assertLess(s["debtors_paise"], 45_00_000 * R)
        self.assertTrue(all(x["age_days"] <= 30 for x in s["lines"]["debtors"]))
        self.assertEqual(s["changed"], [])

    def test_only_a_final_statement_reaches_the_forecast(self):
        statements.start(B, "2027-01")
        statements.change(B, "2027-01", {"stock_paise": 14_00_000 * R})
        self.assertIsNone(bank.status(B)["drawing_power_paise"])
        statements.finish(B, "2027-01", True)
        runs.invalidate(B)
        self.assertEqual(runs.baseline(B).derived["summary"]["bank"]["usable_limit_paise"], 31_50_000 * R)
        self.assertIn("USED_ABOVE_DRAWING_POWER", bank.status(B)["warnings"])
        for work in (lambda: statements.change(B, "2027-01", {"note": "x"}), lambda: statements.reread(B, "2027-01")):
            with self.assertRaises(statements.StatementError) as caught:
                work()
            self.assertEqual(caught.exception.code, "STATEMENT_FINAL")
        statements.finish(B, "2027-01", False)
        self.assertIsNone(bank.status(B)["drawing_power_paise"])

    def test_months_that_make_no_sense(self):
        for bad in ("2027-02", "2027-13", "0000-01", "2024-01", "20270-1", "abcd-ef"):
            with self.assertRaises(statements.StatementError, msg=bad):
                statements.start(B, bad)
        self.assertEqual(statements.start(B, "2026-12")["as_of"], "2026-12-31")

    def test_the_excel_file(self):
        statements.start(B, "2027-01")
        execute("UPDATE party SET name = '=1+1' WHERE business_id = ? AND name = 'Buyer A'", (B,))
        try:
            s = statements.reread(B, "2027-01")
        finally:
            execute("UPDATE party SET name = 'Buyer A' WHERE business_id = ? AND name = '=1+1'", (B,))
        book = load_workbook(io.BytesIO(statement_files.excel(s, bank.status(B))))
        for sheet in book:
            self.assertEqual(sheet["A1"].value, "Draft for CA review")
            for row in sheet.iter_rows():
                for cell in row:
                    self.assertNotEqual(cell.data_type, "f", cell.coordinate)
        rows = {r[0].value: r[1].value for r in book["Statement"].iter_rows(min_row=6) if r[0].value}
        self.assertEqual(rows["Drawing power"], 42_00_000)
        self.assertEqual(rows["Left"], 3_34_000)
        self.assertEqual(sum(r[4].value for r in book["Debtors"].iter_rows(min_row=7)), 45_00_000)
        self.assertIn("=1+1", [r[0].value for r in book["Debtors"].iter_rows(min_row=7)])

    def test_the_pdf_file_with_names_in_four_scripts(self):
        s = statements.start(B, "2027-01")
        s["lines"]["debtors"][0]["name"] = "ಶ್ರೀ <b>ಲಕ್ಷ್ಮಿ</b> & श्री कृष्ण ஸ்ரீ Metals"
        s["note"] = "Checked & counted <here>"
        made = statement_files.pdf(s, bank.status(B))
        self.assertTrue(made.startswith(b"%PDF-"))
        self.assertGreater(len(made), 10_000)


class Access(OnTheStoryDay):
    def test_the_sample_desk_puts_trouble_first(self):
        ca = demo("ca")
        self.assertEqual(ca.get("/api/me").json()["user"]["role"], "CA")
        clients = ca.get("/api/ca/clients").json()["clients"]
        self.assertEqual([(c["name"], c["account"]["warnings"]) for c in clients], [
            ("Sample client 3", ["USED_ABOVE_DRAWING_POWER", ]), ("Sample client 2", ["STATEMENT_TOO_OLD"]), ("Sample factory", [])])

    def test_a_ca_sees_only_statements_and_only_of_their_clients(self):
        ca, other, owner = demo("ca"), demo("ca"), demo("factory")
        mine, theirs = ca.get("/api/ca/clients").json()["clients"][0]["id"], other.get("/api/ca/clients").json()["clients"][0]["id"]
        self.assertEqual(ca.get("/api/statements", params={"client": mine}).status_code, 200)
        for path in ("/api/statements", "/api/statements/2026-12", "/api/statements/2026-12/file.pdf"):
            self.assertEqual(ca.get(path, params={"client": theirs}).json()["error"]["code"], "NO_CLIENT")
            self.assertEqual(ca.get(path).json()["error"]["code"], "NO_CLIENT")
            self.assertEqual(owner.get(path, params={"client": mine}).status_code, 404)
        self.assertEqual(ca.put("/api/statements/2026-12", params={"client": theirs}, json={"note": "x"}).status_code, 404)
        for path in ("/api/bank", "/api/answers", "/api/book/summary", "/api/inventory", "/api/settings", "/api/export", "/api/morning", "/api/alerts", "/api/ca/access"):
            self.assertEqual(ca.get(path).status_code, 403, path)
        self.assertEqual(owner.get("/api/ca/clients").status_code, 403)

    def test_the_whole_month_over_http(self):
        ca = demo("ca")
        q = {"client": next(c["id"] for c in ca.get("/api/ca/clients").json()["clients"] if c["name"] == "Sample client 2")}
        self.assertEqual(ca.post("/api/statements", params=q, json={"period": "2027-01"}).json()["drawing_power_paise"], 42_00_000 * R)
        changed = ca.put("/api/statements/2027-01", params=q, json={"debtors_paise": 40_00_000 * R, "note": "Two bills disputed"}).json()
        self.assertEqual(changed["drawing_power_paise"], 39_00_000 * R)
        self.assertEqual(ca.post("/api/statements/2027-01/final", params=q).json()["status"], "FINAL")
        self.assertEqual(ca.put("/api/statements/2027-01", params=q, json={"note": "late"}).status_code, 409)
        for kind, start in (("xlsx", b"PK"), ("pdf", b"%PDF")):
            got = ca.get(f"/api/statements/2027-01/file.{kind}", params=q)
            self.assertTrue(got.content.startswith(start))
            self.assertIn(f"stock-statement-2027-01-draft.{kind}", got.headers["content-disposition"])
        after = next(c for c in ca.get("/api/ca/clients").json()["clients"] if c["id"] == q["client"])
        self.assertEqual(after["account"]["warnings"], [])
        self.assertEqual(ca.post("/api/statements/2027-01/reopen", params=q).json()["status"], "DRAFT")

    def test_an_owner_lets_a_ca_in_and_out(self):
        ca, owner = fresh(), fresh()
        made = ca.post("/api/auth/signup", json={"name": "Test CA", "email": "ca@example.test", "password": "long enough 1", "password_confirmation": "long enough 1", "kind": "CA"})
        self.assertEqual(made.json()["user"]["role"], "CA", made.text)
        owner.post("/api/auth/signup", json={"name": "Test owner", "email": "own@example.test", "password": "long enough 1", "password_confirmation": "long enough 1"})
        self.assertEqual(ca.get("/api/ca/clients").json()["clients"], [])
        self.assertEqual(owner.post("/api/ca/access", json={"email": "nobody@example.test"}).json()["error"]["code"], "NO_CA_ACCOUNT")
        self.assertEqual(owner.post("/api/ca/access", json={"email": "own@example.test"}).json()["error"]["code"], "NO_CA_ACCOUNT")
        given = owner.post("/api/ca/access", json={"email": " CA@example.test "}).json()["cas"]
        self.assertEqual(len(given), 1)
        self.assertEqual(len(ca.get("/api/ca/clients").json()["clients"]), 1)
        self.assertEqual(owner.delete(f"/api/ca/access/{given[0]['id']}").json()["cas"], [])
        self.assertEqual(ca.get("/api/ca/clients").json()["clients"], [])

    def test_supervisors_and_the_shared_demo(self):
        self.assertEqual(signed_in("supervisor@ripple.demo").get("/api/statements").status_code, 403)
        self.assertEqual(signed_in("owner@ripple.demo").post("/api/statements", json={"period": "2027-01"}).status_code, 403)

    def test_the_bell_warns_the_owner(self):
        owner = demo("factory")
        business = owner.get("/api/statements").json()
        self.assertEqual(business["business"]["name"], "Sample factory")
        s = owner.post("/api/statements", json={"period": "2027-01"}).json()
        self.assertEqual(s["before"]["period"], "2026-12")
        owner.put("/api/statements/2027-01", json={"stock_paise": 0})
        owner.post("/api/statements/2027-01/final")
        self.assertIn("USED_ABOVE_DRAWING_POWER", [a.get("warning") for a in owner.get("/api/alerts").json()["alerts"]])


if __name__ == "__main__":
    unittest.main()
