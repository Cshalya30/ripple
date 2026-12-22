"""Writes the sample factory's books in the three layouts Tally exports, so the import can be tried without a real company.

The company name in every file says it is a sample. Only the open bills and the stock are here: orders, planned purchases and the bank limit are
not in these three reports in Tally either.
"""
from __future__ import annotations

import io
from datetime import date, timedelta
from html import escape

from .sample_factory import BUYERS, MATERIALS, OWED_TO_US, SUPPLIERS, WE_OWE

COMPANY = "Sample factory (sample data)"
TITLES = {"bills-receivable": "Bills Receivable", "bills-payable": "Bills Payable", "stock-summary": "Stock Summary"}
FILES = tuple(f"{name}.{ext}" for name in TITLES for ext in ("xlsx", "xml"))
MEDIA = {"xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", "xml": "application/xml"}


def _short(day: date) -> str:
    return f"{day.day}-{day:%b-%y}"


def _bills(name: str, anchor: date) -> list[tuple[date, str, str, int, date]]:
    parties = {k: label for k, label, *_ in BUYERS + SUPPLIERS}
    source = [row[:5] for row in OWED_TO_US] if name == "bills-receivable" else WE_OWE
    rows = [(anchor + timedelta(days=made), number, parties[k], rupees, anchor + timedelta(days=due)) for number, k, rupees, made, due in source]
    return sorted(rows, key=lambda r: (r[0], r[1]))


def _stock() -> list[tuple[str, int, str, int]]:
    return [(label, stock, unit, cost) for _, _, label, unit, _, _, _, cost, stock in MATERIALS if stock]


def sample_file(filename: str, anchor: date) -> bytes:
    name, ext = filename.rsplit(".", 1)
    return (_xlsx if ext == "xlsx" else _xml)(name, anchor)


def _xml(name: str, anchor: date) -> bytes:
    out = ["<ENVELOPE>"]
    if name == "stock-summary":
        for label, stock, unit, cost in _stock():
            out.append(f" <DSPACCNAME>\n  <DSPDISPNAME>{escape(label)}</DSPDISPNAME>\n </DSPACCNAME>\n <DSPSTKINFO>\n  <DSPSTKCL>\n   <DSPCLQTY>{stock} {unit}</DSPCLQTY>\n"
                       f"   <DSPCLRATE>{cost}.00</DSPCLRATE>\n   <DSPCLAMTA>-{stock * cost}.00</DSPCLAMTA>\n  </DSPSTKCL>\n </DSPSTKINFO>")
    else:
        sign = "-" if name == "bills-receivable" else ""
        for made, number, party, rupees, due in _bills(name, anchor):
            late = (anchor - due).days
            out.append(f" <BILLFIXED>\n  <BILLDATE>{_short(made)}</BILLDATE>\n  <BILLREF>{number}</BILLREF>\n  <BILLPARTY>{escape(party)}</BILLPARTY>\n </BILLFIXED>\n"
                       f" <BILLCL>{sign}{rupees}.00</BILLCL>\n <BILLDUE>{_short(due)}</BILLDUE>\n <BILLOVERDUE>{late if late > 0 else ''}</BILLOVERDUE>")
    return ("\n".join(out) + "\n</ENVELOPE>\n").encode("utf-8")


def _xlsx(name: str, anchor: date) -> bytes:
    from openpyxl import Workbook
    from openpyxl.styles import Font
    book = Workbook()
    sheet = book.active
    sheet.title = TITLES[name]
    year = anchor.year if anchor.month >= 4 else anchor.year - 1
    for text in (COMPANY, TITLES[name], f"{_short(date(year, 4, 1))} to {_short(anchor)}"):
        sheet.append([text])
    if name == "stock-summary":
        sheet.append(["", "Closing Balance"])
        sheet.append(["Particulars", "Quantity", "Rate", "Value"])
        total = 0
        for label, stock, unit, cost in _stock():
            sheet.append([label, stock, cost, stock * cost])
            sheet.cell(sheet.max_row, 2).number_format = f'0.000 "{unit}"' if unit == "kg" else f'0 "{unit}"'
            total += stock * cost
        sheet.append(["Grand Total", None, None, total])
        widths = (34, 16, 12, 16)
    else:
        sheet.append(["Date", "Ref. No.", "Party's Name", "Pending", "Due on", "Overdue"])
        sheet.append(["", "", "", "Amount", "", "by days"])
        total = 0
        for made, number, party, rupees, due in _bills(name, anchor):
            sheet.append([made, number, party, rupees, due, max(0, (anchor - due).days) or None])
            sheet.cell(sheet.max_row, 1).number_format = sheet.cell(sheet.max_row, 5).number_format = "d-mmm-yy"
            total += rupees
        sheet.append([None, None, None, total])
        widths = (12, 14, 26, 16, 12, 10)
    for row in sheet.iter_rows(min_row=4, max_col=6):
        for cell in row:
            if isinstance(cell.value, int) and cell.number_format == "General":
                cell.number_format = "0.00"
    for column, width in zip("ABCDEF", widths):
        sheet.column_dimensions[column].width = width
    sheet["A1"].font = Font(bold=True)
    out = io.BytesIO()
    book.save(out)
    return out.getvalue()
