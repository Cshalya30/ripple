"""Tally exports: every line is either understood or listed with a reason, and what is saved gives the same day and the same answers as the website.

The XML shapes follow public TallyPrime captures (docs/TALLY.md). None of this has met a real factory's file yet.
"""
from __future__ import annotations

import io
import os
import time
import unittest
import zipfile
from datetime import date
from unittest import mock

from support import client, sandbox, signed_in

from openpyxl import Workbook

from backend.app.core.db import query, today
from backend.app.main import MAX_BODY_BYTES
from backend.app.records.sample_factory import MATERIALS, OWED_TO_US, STORY_DAY, WE_OWE
from backend.app.records.tally import TallyError, parse_tally, read_amount, read_date, read_quantity
from backend.app.records.tally_samples import FILES, sample_file
from backend.app.services.drafts import DraftBox

WRITE = {"X-Ripple": "1"}


def bill(ref="B-1", party="Buyer X", amount="-1000.00", made="1-May-26", due="31-May-26"):
    return (f"<BILLFIXED><BILLDATE>{made}</BILLDATE><BILLREF>{ref}</BILLREF><BILLPARTY>{party}</BILLPARTY></BILLFIXED>"
            f"<BILLCL>{amount}</BILLCL><BILLDUE>{due}</BILLDUE><BILLOVERDUE></BILLOVERDUE>")


def envelope(*parts) -> bytes:
    return ("<ENVELOPE>" + "".join(parts) + "</ENVELOPE>").encode()


def item(name, qty="", value=""):
    return f"<DSPACCNAME><DSPDISPNAME>{name}</DSPDISPNAME></DSPACCNAME><DSPSTKINFO><DSPSTKCL><DSPCLQTY>{qty}</DSPCLQTY><DSPCLAMTA>{value}</DSPCLAMTA></DSPSTKCL></DSPSTKINFO>"


def sheet(*rows) -> bytes:
    book = Workbook()
    for row in rows:
        book.active.append(list(row))
    out = io.BytesIO()
    book.save(out)
    return out.getvalue()


HEAD = ("Date", "Ref. No.", "Party's Name", "Pending Amount", "Due on", "Overdue by days")


def reasons(file):
    return [x["reason"] for x in file.left_out]


class Values(unittest.TestCase):
    def test_dates(self):
        for value in ("1-May-26", "01/05/2026", "1.5.26", "2026-05-01", "1 May 2026", 46143, date(2026, 5, 1)):
            self.assertEqual(read_date(value), date(2026, 5, 1), value)
        for value in ("", None, "soon", "32-Jan-26", "30-Feb-26", "1-Foo-26", 12, True):
            self.assertIsNone(read_date(value), value)

    def test_amounts_are_exact_paise(self):
        for value, expected in (("1,45,000.00", (14500000, "")), ("₹ 12.50 Dr", (1250, "DR")), ("(-)45.10", (-4510, "")), ("(45.10)", (-4510, "")), (1234.05, (123405, "")),
                                ("Rs. 7 Cr", (700, "CR")), ("-0.10", (-10, "")), (0.1 + 0.2, (30, ""))):
            self.assertEqual(read_amount(value), expected, value)
        self.assertEqual(read_amount(500, '0.00 "Cr"'), (50000, "CR"))
        for value in ("", None, "nan", "inf", float("nan"), float("inf"), "12a", "1e9", "--4", True, "9" * 30):
            self.assertIsNone(read_amount(value), value)

    def test_quantities(self):
        self.assertEqual([str(x) for x in read_quantity("4,000.000 kg")], ["4000.000", "kg"])
        self.assertEqual([str(x) for x in read_quantity(18, '0 "Nos"')], ["18", "Nos"])
        self.assertEqual(read_quantity("10 Box 5 Nos"), "TWO_UNITS")
        self.assertEqual(read_quantity(""), "NO_QUANTITY")
        self.assertEqual(read_quantity("many"), "BAD_QUANTITY")


class BillsXml(unittest.TestCase):
    def test_every_bill_is_understood_or_listed(self):
        file = parse_tally("RECEIVABLE", envelope(
            bill("OK-1"), bill("NO-AMT", amount=""), bill("BAD-AMT", amount="abc"), bill("ZERO", amount="0.00"), bill("ADV", amount="500.00"), bill("NO-PARTY", party=""),
            bill("NO-DATE", made=""), bill("BAD-DATE", made="99-May-26"), bill("BAD-DUE", due="later"), bill("BACK", due="1-Apr-26"), bill("OK-1"), bill("", amount="-7.00"), bill("OK-2", due="")))
        self.assertEqual([r["number"] for r in file.rows], ["OK-1", "No number 2026-05-01", "OK-2"])
        self.assertEqual(reasons(file), ["NO_AMOUNT", "BAD_AMOUNT", "ZERO_AMOUNT", "ADVANCE", "NO_PARTY", "NO_DATE", "BAD_DATE", "BAD_DUE_DATE", "DUE_BEFORE_BILL", "DUPLICATE"])
        self.assertEqual(len(file.rows) + len(file.left_out), file.lines)
        self.assertTrue(file.rows[2]["no_due_date"])
        self.assertEqual(file.rows[2]["due_date"], file.rows[2]["date"])
        self.assertIn("BAD-AMT", file.left_out[1]["text"])

    def test_utf16_without_a_mark_and_illegal_characters(self):
        text = envelope(bill("A&#4;B", party="Sharma &amp; Sons")).decode()
        for data in (text.encode("utf-16-le"), text.encode("utf-16"), text.encode("utf-8-sig")):
            row = parse_tally("RECEIVABLE", data).rows[0]
            self.assertEqual((row["party"], row["number"], row["amount_paise"]), ("Sharma & Sons", "A B", 100000))

    def test_the_wrong_report_is_refused(self):
        for report, data, found in (("RECEIVABLE", envelope(bill(amount="5.00")), "PAYABLE"), ("PAYABLE", envelope(bill()), "RECEIVABLE"),
                                    ("STOCK", envelope(bill()), "BILLS"), ("PAYABLE", envelope(item("Bolt", "1 Nos", "-1")), "STOCK")):
            with self.assertRaises(TallyError) as caught:
                parse_tally(report, data)
            self.assertEqual((caught.exception.code, caught.exception.details["found"]), ("TALLY_WRONG_REPORT", found))

    def test_files_that_cannot_be_read_say_why(self):
        bomb = b'<!DOCTYPE x [<!ENTITY a "aaaa"><!ENTITY b "&a;&a;">]><ENVELOPE><BILLCL>&b;</BILLCL></ENVELOPE>'
        for data, code in ((b"", "TALLY_EMPTY"), (b"hello", "TALLY_NOT_RECOGNISED"), (b"<ENVELOPE><A>", "TALLY_DAMAGED"), (b"<ENVELOPE></ENVELOPE>", "TALLY_NO_ROWS"),
                           (b"<ENVELOPE><STATUS>0</STATUS></ENVELOPE>", "TALLY_SAYS_ERROR"), (bomb, "TALLY_DAMAGED"), (b"PK\x03\x04junk", "TALLY_DAMAGED"), (b"<other/>", "TALLY_NOT_RECOGNISED"),
                           (b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1rest", "TALLY_OLD_EXCEL"), (sheet(("Hello",), ("World",)), "TALLY_NO_HEADINGS")):
            with self.assertRaises(TallyError) as caught:
                parse_tally("RECEIVABLE", data)
            self.assertEqual(caught.exception.code, code, data[:40])

    def test_a_small_file_that_unpacks_to_a_huge_one_is_refused(self):
        out = io.BytesIO()
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("xl/worksheets/sheet1.xml", b"0" * (65 * 1024 * 1024))
        with self.assertRaises(TallyError) as caught:
            parse_tally("STOCK", out.getvalue())
        self.assertEqual(caught.exception.code, "TALLY_TOO_LARGE")


class BillsExcel(unittest.TestCase):
    def test_two_line_headings_party_on_its_own_line_and_the_total(self):
        file = parse_tally("RECEIVABLE", sheet(
            ("Some Works",), ("Bills Receivable",), ("1-Apr-26 to 31-Jul-26",), ("Date", "Ref. No.", "Party's Name", "Pending", "Due on", "Overdue"), ("", "", "", "Amount", "", "by days"),
            (None, None, "Sharma Tools"), (date(2026, 5, 1), "S-1", None, 100, date(2026, 6, 1), 3), ("2-May-26", "S-2", None, "250.50 Dr", "2-Jun-26"),
            ("3-May-26", 77.0, "Rao Metals", 10, "3-Jun-26"), ("4-May-26", "S-3", "Rao Metals", "20 Cr", "3-Jun-26"), ("see note below",), (None, None, "Grand Total", 380.5)))
        self.assertEqual([(r["party"], r["number"], r["amount_paise"]) for r in file.rows], [("Sharma Tools", "S-1", 10000), ("Sharma Tools", "S-2", 25050), ("Rao Metals", "77", 1000)])
        self.assertEqual(reasons(file), ["ADVANCE", "NOT_A_BILL"])
        self.assertEqual((file.company, file.period, file.file_total_paise), ("Some Works", "1-Apr-26 to 31-Jul-26", 38050))

    def test_minus_signs_mean_an_advance_unless_the_whole_file_is_minus(self):
        mixed = parse_tally("PAYABLE", sheet(HEAD, ("1-May-26", "A", "S", 5), ("1-May-26", "B", "S", 5), ("1-May-26", "C", "S", -5)))
        self.assertEqual((len(mixed.rows), reasons(mixed)), (2, ["ADVANCE"]))
        minus = parse_tally("RECEIVABLE", sheet(HEAD, ("1-May-26", "A", "S", -5), ("1-May-26", "B", "S", -5)))
        self.assertEqual([r["amount_paise"] for r in minus.rows], [500, 500])

    def test_the_title_decides_which_report_it_is(self):
        with self.assertRaises(TallyError) as caught:
            parse_tally("RECEIVABLE", sheet(("Co",), ("Bills Payable",), HEAD, ("1-May-26", "A", "S", 5)))
        self.assertEqual(caught.exception.details["found"], "PAYABLE")

    def test_html_saved_as_xls(self):
        rows = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>" for row in (HEAD, ("1-May-26", "A-1", "Rao &amp; Co", "1,000.00", "1-Jun-26", "")))
        file = parse_tally("RECEIVABLE", f"<html><body><table>{rows}</table></body></html>".encode())
        self.assertEqual((file.format, file.rows[0]["party"], file.rows[0]["amount_paise"]), ("HTML", "Rao & Co", 100000))


class Stock(unittest.TestCase):
    def test_groups_are_not_counted_twice(self):
        file = parse_tally("STOCK", envelope(
            item("Raw", "", "-600"), item("Steel", "", "-500"), item("Bar", "10 kg", "-300"), item("Sheet", "4 kg", "-200"), item("Bolts", "50 Nos", "-100"), item("Oil", "2 L", "-90")))
        self.assertEqual([r["name"] for r in file.rows], ["Bar", "Sheet", "Bolts", "Oil"])
        self.assertEqual([x["reason"] for x in file.left_out], ["GROUP_TOTAL", "GROUP_TOTAL"])
        self.assertEqual(file.total_paise, 69000)

    def test_a_group_that_prints_a_quantity(self):
        file = parse_tally("STOCK", envelope(item("Bars", "14 kg", "-500"), item("Bar 40", "10 kg", "-300"), item("Bar 25", "4 kg", "-200")))
        self.assertEqual(([r["name"] for r in file.rows], reasons(file)), (["Bar 40", "Bar 25"], ["GROUP_TOTAL"]))

    def test_stock_that_cannot_be_used_is_listed(self):
        file = parse_tally("STOCK", envelope(
            item("Good", "3 Nos", "-30"), item("Below", "-5 Nos", ""), item("Minus", "5 Nos", "50"), item("Group only", "", "-70"), item("Empty"), item("Two", "1 Box 5 Nos", "-9"),
            item("Odd", "2 Nos", "x"), item("Good", "1 Nos", "-1"), item("Free", "4 Nos", "")))
        self.assertEqual([(r["name"], r["value_paise"]) for r in file.rows], [("Good", 3000), ("Free", None)])
        self.assertEqual(reasons(file), ["BELOW_ZERO", "BELOW_ZERO", "NO_QUANTITY", "NOTHING_IN_STOCK", "TWO_UNITS", "BAD_AMOUNT", "DUPLICATE"])

    def test_closing_columns_are_used_when_opening_is_shown_too(self):
        file = parse_tally("STOCK", sheet(("Particulars", "Opening", "", "", "Closing"), ("", "Quantity", "Rate", "Value", "Quantity", "Rate", "Value"), ("Bar", 1, 1, 1, 9, 2, 18), ("Grand Total", None, None, 1, None, None, 18)))
        self.assertEqual((file.rows[0]["quantity"], file.rows[0]["value_paise"], file.file_total_paise), ("9", 1800, 1800))


class Samples(unittest.TestCase):
    def test_every_sample_reads_cleanly_and_both_formats_agree(self):
        totals = {"bills-receivable": sum(r[2] for r in OWED_TO_US), "bills-payable": sum(r[2] for r in WE_OWE), "stock-summary": sum(m[7] * m[8] for m in MATERIALS)}
        kinds = {"bills-receivable": "RECEIVABLE", "bills-payable": "PAYABLE", "stock-summary": "STOCK"}
        seen = {}
        for name in FILES:
            stem = name.rsplit(".", 1)[0]
            file = parse_tally(kinds[stem], sample_file(name, STORY_DAY))
            self.assertEqual((file.left_out, file.total_paise), ([], totals[stem] * 100), name)
            self.assertIn(file.file_total_paise, (None, file.total_paise))
            rows = [{k: v for k, v in r.items() if k != "line"} for r in file.rows]
            self.assertEqual(seen.setdefault(stem, rows), rows)


def upload(who, report, data, name="file.xlsx"):
    return who.post(f"/api/tally/preview?report={report}", content=data, headers={**WRITE, "X-Filename": name})


class Import(unittest.TestCase):
    def factory(self, sample="factory-empty"):
        who = client()
        self.assertEqual(who.post(f"/api/auth/demo?sample={sample}", headers=WRITE).status_code, 200)
        return who

    def test_a_tally_export_goes_in_and_the_story_comes_out(self):
        for ext in ("xlsx", "xml"):
            with self.subTest(ext), mock.patch.dict(os.environ, {"RIPPLE_TODAY": STORY_DAY.isoformat()}):
                who = self.factory()
                drafts = []
                for report, name in (("RECEIVABLE", "bills-receivable"), ("PAYABLE", "bills-payable"), ("STOCK", "stock-summary")):
                    got = who.get(f"/api/tally/samples/{name}.{ext}")
                    self.assertEqual(got.status_code, 200)
                    seen = upload(who, report, got.content)
                    self.assertEqual(seen.status_code, 200, seen.text)
                    self.assertTrue(all(r["status"] == ("changed" if report == "STOCK" else "new") for r in seen.json()["rows"]))
                    drafts.append(seen.json()["draft_id"])
                self.assertEqual(upload(who, "RECEIVABLE", who.get(f"/api/tally/samples/bills-receivable.{ext}").content).json()["overdue"], {"count": 1, "amount_paise": 1_20_000_00})
                saved = who.post("/api/tally/apply", headers=WRITE, json={"draft_ids": drafts})
                self.assertEqual(saved.status_code, 200, saved.text)
                self.assertEqual(saved.json()["saved"]["RECEIVABLE"]["added"], len(OWED_TO_US))
                a = who.get("/api/answers").json()
                self.assertEqual((a["over"]["date"], a["over"]["over_paise"]), ("2027-01-18", 1_39_550_00))
                self.assertEqual(a["answers"]["cash"]["amount_paise"], 1_39_550_00)
                self.assertEqual((a["answers"]["chase"]["bills"][0]["invoice_number"], a["answers"]["chase"]["lowest"]["room_paise"]), ("INV-0231", 5_450_00))
                self.assertEqual((a["answers"]["hold"]["purchase"]["to"], a["answers"]["hold"]["purchase"]["orders"]), ("2027-01-20", [{"order_id": "SO-0112", "days": 2}]))

    def test_the_second_export_updates_closes_and_leaves_alone(self):
        who = self.factory("factory")
        day = today().isoformat()
        rows = (HEAD, (day, "INV-0231", "buyer a", 100_000, "31-Dec-27"), (day, "NEW-1", "Brand New", 5, "31-Dec-27"), (day, "INV-0100", "Buyer A", 9, "31-Dec-27"), (day, "INV-0226", "Buyer B", "oops", "31-Dec-27"))
        seen = upload(who, "RECEIVABLE", sheet(*rows)).json()
        self.assertEqual([r["status"] for r in seen["rows"]], ["changed", "new", "paid_here"])
        self.assertEqual([x["reason"] for x in seen["left_out"]], ["BAD_AMOUNT"])
        self.assertNotIn("INV-0226", [m["number"] for m in seen["missing"]], "a bill that could not be read is not a settled bill")
        self.assertIn("INV-0228", [m["number"] for m in seen["missing"]])
        before = self.bills(who)
        self.assertEqual(before["INV-0231"]["amount_paise"], 1_45_000_00, "a preview saves nothing")
        saved = who.post("/api/tally/apply", headers=WRITE, json={"draft_ids": [seen["draft_id"]]}).json()["saved"]["RECEIVABLE"]
        self.assertEqual((saved["added"], saved["updated"], saved["closed"], saved["left_out"]), (1, 1, 7, 2))
        after = self.bills(who)
        self.assertEqual((after["INV-0231"]["amount_paise"], after["INV-0231"]["due_date"]), (1_00_000_00, "2027-12-31"))
        self.assertEqual((after["INV-0228"]["status"], after["INV-0228"]["paid_date"]), ("PAID", None))
        self.assertEqual((after["INV-0226"]["status"], after["INV-0100"]["status"]), ("OPEN", "PAID"))
        self.assertEqual(who.post("/api/tally/apply", headers=WRITE, json={"draft_ids": [seen["draft_id"]]}).status_code, 404, "one preview is saved once")

    def bills(self, who):
        return {b["number"]: b for b in query("SELECT i.* FROM invoice i JOIN user u ON u.business_id = i.business_id WHERE u.id = ? AND i.kind = 'RECEIVABLE'", (who.get("/api/me").json()["user"]["id"],))}

    def test_stock_keeps_the_value_the_books_give(self):
        who = self.factory("factory")
        data = envelope(item("Castings, rough", "3 Nos", "-100.00"), item("Paint", "2.5 tin", "-10"), item("Fasteners M8", "5 kg", "-1"), item("Steel sheet 2 mm", "18000 kg", "-1116000"))
        seen = upload(who, "STOCK", data).json()
        self.assertEqual({r["name"]: r["status"] for r in seen["rows"]}, {"Castings, rough": "changed", "Paint": "new", "Fasteners M8": "other_unit", "Steel sheet 2 mm": "changed"})
        self.assertEqual([m["name"] for m in seen["missing"]], ["Steel round bar 25 mm"])
        self.assertEqual(who.post("/api/tally/apply", headers=WRITE, json={"draft_ids": [seen["draft_id"]]}).status_code, 200)
        from backend.app.services.bank import books_figures
        business = query("SELECT business_id FROM user WHERE id = ?", (who.get("/api/me").json()["user"]["id"],))[0]["business_id"]
        values = {line["name"]: line["value_paise"] for line in books_figures(business, today(), 90)["lines"]["stock"]}
        self.assertEqual(values, {"Castings, rough": 100_00, "Paint": 10_00, "Fasteners M8": 62_125 * 800, "Steel sheet 2 mm": 11_16_000_00})
        again = upload(who, "STOCK", data).json()
        self.assertEqual({r["status"] for r in again["rows"]}, {"same", "other_unit"})

    def test_who_may_import(self):
        data = envelope(bill())
        self.assertEqual(upload(signed_in("supervisor@ripple.demo"), "RECEIVABLE", data).status_code, 403)
        self.assertEqual(upload(client(), "RECEIVABLE", data).status_code, 401)
        shared = signed_in("owner@ripple.demo")
        seen = upload(shared, "RECEIVABLE", data)
        self.assertEqual(shared.post("/api/tally/apply", headers=WRITE, json={"draft_ids": [seen.json()["draft_id"]]}).status_code, 403)
        other = sandbox()
        self.assertEqual(other.post("/api/tally/apply", headers=WRITE, json={"draft_ids": [seen.json()["draft_id"]]}).status_code, 404, "another business's upload")

    def test_errors_reach_the_app_with_a_code(self):
        who = sandbox()
        self.assertEqual(upload(who, "STOCK", envelope(bill())).json()["error"]["code"], "TALLY_WRONG_REPORT")
        one, two = (upload(who, "RECEIVABLE", envelope(bill(ref))).json()["draft_id"] for ref in ("A", "B"))
        self.assertEqual(who.post("/api/tally/apply", headers=WRITE, json={"draft_ids": [one, two]}).json()["error"]["code"], "TALLY_SAME_REPORT_TWICE")


class UploadSize(unittest.TestCase):
    """Known issue 7: the 2 MB the CSV reader allows could never arrive, because every body stopped at 256 KB."""

    def test_uploads_may_be_larger_than_other_requests(self):
        who = sandbox()
        rows = b"Party name,Type,Bill amount\n" + b"Kaveri,Customer,10\n" * 1_900 + b" " * 100_000 + b"\n" + b" " * 120_000 + b"\n" + b" " * 1_000 + b"\n"
        self.assertEqual(who.post("/api/setup/csv/preview", content=rows, headers={**WRITE, "X-Filename": "a.csv"}).status_code, 200)
        big = envelope(*[bill(f"B-{i}") for i in range(3_000)])
        self.assertGreater(len(big), MAX_BODY_BYTES)
        self.assertEqual(upload(who, "RECEIVABLE", big).json()["understood"], 3_000)

    def test_the_limits_still_hold(self):
        who = sandbox()
        self.assertEqual(upload(who, "RECEIVABLE", b" " * (8 * 1024 * 1024 + 1)).status_code, 413)
        self.assertEqual(who.post("/api/tally/apply", content=b"x" * (MAX_BODY_BYTES + 1), headers=WRITE).status_code, 413)
        chunks = (b" " * 65536 for _ in range(200))
        self.assertEqual(upload(who, "RECEIVABLE", chunks).status_code, 413, "no length is announced for a body sent in pieces")


class Hostile(unittest.TestCase):
    """Files made to trip the reader. Each must come back quickly, as rows, reasons or a plain error."""

    def quick(self, work):
        started = time.perf_counter()
        result = work()
        self.assertLess(time.perf_counter() - started, 3)
        return result

    def test_long_cells_do_not_hold_up_the_server(self):
        gap = "1" + " " * 60_000 + "x"
        file = self.quick(lambda: parse_tally("RECEIVABLE", envelope(*(bill(ref=f"B-{n}", amount=gap) for n in range(3)))))
        self.assertEqual(reasons(file), ["BAD_AMOUNT"] * 3)
        self.assertIsNone(self.quick(lambda: read_amount(gap)))
        self.assertIsNone(self.quick(lambda: read_date("1" + "-" * 60_000)))
        self.quick(lambda: read_quantity("1", '"' + " " * 60_000))
        title = "1 a" + "to" * 30_000
        self.assertEqual(len(self.quick(lambda: parse_tally("RECEIVABLE", sheet((title,), HEAD, ("1-May-26", "B-1", "A", 10, "31-May-26", 0)))).rows), 1)

    def test_a_huge_character_code_is_a_damaged_file_not_a_crash(self):
        for code in ("9" * 6000, "x" + "f" * 6000):
            with self.assertRaises(TallyError) as caught:
                parse_tally("RECEIVABLE", envelope(bill(party=f"A &#{code};")))
            self.assertEqual(caught.exception.code, "TALLY_DAMAGED")

    def test_control_characters_never_reach_a_name(self):
        html = "<table><tr><td>Date</td><td>Ref. No.</td><td>Party's Name</td><td>Pending Amount</td><td>Due on</td></tr><tr><td>1-May-26</td><td>B-1</td><td>A\x04B</td><td>10</td><td>31-May-26</td></tr></table>"
        self.assertEqual(parse_tally("RECEIVABLE", html.encode()).rows[0]["party"], "A B")


class SecondSheet(unittest.TestCase):
    def book(self):
        book = Workbook()
        book.active.append(list(HEAD))
        book.active.append(["1-May-26", "B-1", "Buyer A", 10, "31-May-26", 0])
        other = book.create_sheet("More")
        other.append(["2-May-26", "INV-0231", "Buyer A", 145000, "15-Jan-27", 0])
        out = io.BytesIO()
        book.save(out)
        return out.getvalue()

    def test_rows_on_another_sheet_are_listed(self):
        file = parse_tally("RECEIVABLE", self.book())
        self.assertEqual((len(file.rows), reasons(file)), (1, ["OTHER_SHEET"]))
        self.assertIn("INV-0231", file.left_out[0]["text"])

    def test_a_bill_on_another_sheet_is_not_treated_as_settled(self):
        who = client()
        self.assertEqual(who.post("/api/auth/demo?sample=factory", headers=WRITE).status_code, 200)
        self.assertEqual(len(who.get("/api/answers").json()["answers"]["chase"]["bills"]), 1)
        found = upload(who, "RECEIVABLE", self.book()).json()
        self.assertNotIn("INV-0231", [m["number"] for m in found["missing"]])


class Drafts(unittest.TestCase):
    def test_the_box_never_grows_without_a_limit(self):
        box = DraftBox(most=5, per_business=2)
        first = box.put("a", 1)
        box.put("a", 2), box.put("a", 3)
        self.assertIsNone(box.get("a", first))
        for i in range(9):
            last = box.put(f"b{i}", i)
        self.assertEqual((len(box), box.get("b8", last), box.get("a", last)), (5, 8, None))
        self.assertIsNone(DraftBox(ttl_s=-1).get("a", DraftBox(ttl_s=-1).put("a", 1)))

    def test_nan_in_a_csv_is_an_error_line_and_paid_rows_are_mentioned(self):
        from backend.app.records.csv_importer import parse_csv
        seen = parse_csv("a.csv", b"Party name,Type,Bill amount,Paid\nA,Customer,nan,0\nB,Customer,inf,0\nC,Customer,10,10\n", today())
        self.assertEqual(len(seen.errors), 2)
        self.assertTrue(any("Row 4" in w for w in seen.warnings))


if __name__ == "__main__":
    unittest.main()
