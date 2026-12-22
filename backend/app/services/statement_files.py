"""The stock statement as an Excel file and as a PDF. Both say "Draft for CA review" on every page: Ripple prepares, a CA checks and signs.

The files hold values, not formulas, so the figures are exactly the ones the server worked out, also in a phone's file preview.
"""
from __future__ import annotations

import io
import threading
from datetime import date
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

from openpyxl import Workbook
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.worksheet import Worksheet

from .messages import rupees

DRAFT = "Draft for CA review"
SAMPLE = "Sample data. Not a real business."
FONTS = Path(__file__).resolve().parents[1] / "assets" / "fonts"
GREEN, CREAM, RED = "0B2E22", "F6EFDF", "A92B17"
MONEY = "[>=10000000]##\\,##\\,##\\,##0.00;[>=100000]##\\,##\\,##0.00;##,##0.00"  # Indian grouping


def long_date(iso: str) -> str:
    day = date.fromisoformat(iso)
    return f"{day.day} {day:%B %Y}"


def month_name(period: str) -> str:
    return f"{date.fromisoformat(period + '-01'):%B %Y}"


def percent(bps: int) -> str:
    return f"{bps / 100:g}%"


def quantity(line: dict[str, Any]) -> str:
    whole, part = divmod(line["qty"], line["unit_factor"] or 1)
    decimals = f"{part / (line['unit_factor'] or 1):.3f}".rstrip("0").rstrip(".")[1:] if part else ""
    return f"{whole:,}{decimals} {line['unit']}"


def warnings(s: dict[str, Any], account: dict[str, Any] | None) -> list[str]:
    out = []
    if s["above_power_paise"]:
        out.append(f"The amount used is {rupees(s['above_power_paise'])} above this drawing power.")
    if account and "STATEMENT_TOO_OLD" in account["warnings"]:
        out.append(f"The last final statement ({long_date(account['statement']['as_of'])}) is too old for the bank's rule set in Ripple.")
    if s["unvalued_items"]:
        out.append("Counted but with no value, so left out: " + ", ".join(s["unvalued_items"]) + ".")
    if s["changed"]:
        out.append("Changed by hand from the books: " + ", ".join(LABELS[k].lower() for k in s["changed"]) + ".")
    return out


LABELS = {"stock_paise": "Stock", "unpaid_suppliers_paise": "Unpaid suppliers", "debtors_paise": "Debtors within the age limit", "debtors_old_paise": "Debtors older than the limit"}


def figures(s: dict[str, Any]) -> list[tuple[str, int, bool]]:
    """Label, amount, and whether it is a total."""
    rows: list[tuple[str, int, bool]] = [
        ("Stock", s["stock_paise"], False),
        ("Less: unpaid suppliers", s["unpaid_suppliers_paise"], False),
        ("Paid stock", s["net_stock_paise"], False),
        (f"Counted from stock, after {percent(s['stock_margin_bps'])} margin", s["from_stock_paise"], False),
        (f"Debtors up to {s['debtor_age_days']} days from the bill date", s["debtors_paise"], False),
        (f"Counted from debtors, after {percent(s['debtor_margin_bps'])} margin", s["from_debtors_paise"], False),
        ("Drawing power", s["drawing_power_paise"], True),
        (f"Not counted: debtors older than {s['debtor_age_days']} days", s["debtors_old_paise"], False),
    ]
    if s["limit_paise"] is not None:
        rows += [("Bank limit", s["limit_paise"], False), ("Can be used: the lower of the two", s["usable_limit_paise"], True),
                 ("Used today", s["used_paise"], False), ("Left" if s["room_paise"] >= 0 else "Over", abs(s["room_paise"]), True)]
    return rows


# ---------------------------------------------------------------- Excel

def _put(ws: Worksheet, row: int, column: int, value: Any, **style: Any) -> None:
    cell = ws.cell(row, column)
    if isinstance(value, str):
        cell.value = ILLEGAL_CHARACTERS_RE.sub(" ", value)
        cell.data_type = "s"  # a name that starts with "=" stays a name, it never becomes a formula
    else:
        cell.value = value
    for key, setting in style.items():
        setattr(cell, key, setting)


def _head(ws: Worksheet, s: dict[str, Any], title: str) -> int:
    _put(ws, 1, 1, DRAFT, font=Font(bold=True, color=RED, size=12))
    _put(ws, 2, 1, s["business"]["name"], font=Font(bold=True, size=14))
    _put(ws, 3, 1, f"{title}, as on {long_date(s['as_of'])}")
    if s["business"]["is_sample"]:
        _put(ws, 4, 1, SAMPLE, font=Font(bold=True))
    ws.sheet_view.showGridLines = False
    ws.page_setup.orientation, ws.page_setup.paperSize, ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = "portrait", 9, 1, 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.oddHeader.center.text = DRAFT
    return 6


def _table(ws: Worksheet, start: int, heads: list[str], rows: list[list[Any]], widths: list[int]) -> None:
    for i, (head, width) in enumerate(zip(heads, widths), 1):
        _put(ws, start, i, head, font=Font(bold=True, color=CREAM), fill=PatternFill("solid", fgColor=GREEN), alignment=Alignment(wrap_text=True, vertical="center"))
        ws.column_dimensions[chr(64 + i)].width = width
    for r, row in enumerate(rows, start + 1):
        for c, value in enumerate(row, 1):
            _put(ws, r, c, value, **({"number_format": MONEY} if isinstance(value, float) else {}))
    ws.freeze_panes = ws.cell(start + 1, 1)


def excel(s: dict[str, Any], account: dict[str, Any] | None) -> bytes:
    book = Workbook()
    ws = book.active
    ws.title = "Statement"
    row = _head(ws, s, f"Stock statement for {month_name(s['period'])}")
    ws.column_dimensions["A"].width, ws.column_dimensions["B"].width = 58, 20
    line = Side(style="thin", color="999999")
    for label, amount, total in figures(s):
        _put(ws, row, 1, label, font=Font(bold=total))
        _put(ws, row, 2, amount / 100, number_format=MONEY, font=Font(bold=total), **({"border": Border(top=line, bottom=line)} if total else {}))
        row += 1
    for text in [*warnings(s, account), *([f"Note: {s['note']}"] if s["note"] else [])]:
        row += 1
        _put(ws, row, 1, text, alignment=Alignment(wrap_text=True, vertical="top"))
    row += 3
    _put(ws, row, 1, f"For {s['business']['name']}")
    _put(ws, row, 2, "Checked by CA")
    lines = s["lines"]
    sheet = book.create_sheet("Stock")
    _table(sheet, _head(sheet, s, "Stock"), ["Item", "Quantity", "Value, Rs"], [[x["name"], quantity(x), x["value_paise"] / 100] for x in lines["stock"]], [44, 20, 18])
    for title, rows in [("Unpaid suppliers", lines["suppliers"]), ("Debtors", lines["debtors"]), ("Older debtors", lines["debtors_old"])]:
        sheet = book.create_sheet(title)
        _table(sheet, _head(sheet, s, title), ["Name", "Bill", "Bill date", "Days", "Amount, Rs"],
               [[x["name"], x["number"], long_date(x["invoice_date"]), x["age_days"], x["amount_paise"] / 100] for x in rows], [36, 18, 20, 9, 18])
    out = io.BytesIO()
    book.save(out)
    return out.getvalue()


# ---------------------------------------------------------------- PDF

_fonts_ready = False
_lock = threading.Lock()
SCRIPTS = [((0x0900, 0x097F), "AnekDevanagari"), ((0x0C80, 0x0CFF), "AnekKannada"), ((0x0B80, 0x0BFF), "AnekTamil")]


def _fonts() -> None:
    global _fonts_ready
    with _lock:
        if _fonts_ready:
            return
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont
        for name in ("AnekLatin-Regular", "AnekLatin-Bold"):
            pdfmetrics.registerFont(TTFont(name, FONTS / f"{name}.ttf"))
        for _, name in SCRIPTS:
            pdfmetrics.registerFont(TTFont(name, FONTS / f"{name}-Regular.ttf", shapable=True))
        _fonts_ready = True


def _markup(text: str) -> str:
    """Escape the text and switch font wherever it changes script, so a name in Kannada or Hindi prints as letters and not as boxes."""
    out, run, current = [], "", None
    for char in str(text):
        script = next((name for (low, high), name in SCRIPTS if low <= ord(char) <= high), None)
        if char in " \u200c\u200d" and current:
            script = current
        if script != current and run:
            out.append(f'<font name="{current}">{escape(run)}</font>' if current else escape(run))
            run = ""
        current = script
        run += char
    out.append(f'<font name="{current}">{escape(run)}</font>' if current else escape(run))
    return "".join(out)


def pdf(s: dict[str, Any], account: dict[str, Any] | None) -> bytes:
    from reportlab.lib.colors import HexColor
    from reportlab.lib.enums import TA_RIGHT
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.platypus import KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    _fonts()
    green, red, rule = HexColor(f"#{GREEN}"), HexColor(f"#{RED}"), HexColor("#B9AD93")
    body = ParagraphStyle("body", fontName="AnekLatin-Regular", fontSize=10, leading=14, textColor=green, shaping=1)
    bold = ParagraphStyle("bold", parent=body, fontName="AnekLatin-Bold")
    money, money_bold = ParagraphStyle("money", parent=body, alignment=TA_RIGHT), ParagraphStyle("money-bold", parent=bold, alignment=TA_RIGHT)
    title = ParagraphStyle("title", parent=bold, fontSize=20, leading=25)
    heading = ParagraphStyle("heading", parent=bold, fontSize=13, leading=18, spaceBefore=16, spaceAfter=4)
    alert = ParagraphStyle("alert", parent=body, textColor=red)

    def p(text: Any, style: ParagraphStyle = body) -> Paragraph:
        return Paragraph(_markup(text), style)

    def page(canvas, doc) -> None:
        canvas.saveState()
        canvas.setFillColor(red)
        canvas.setFont("AnekLatin-Bold", 11)
        canvas.drawString(18 * mm, A4[1] - 13 * mm, DRAFT)
        canvas.setFillColor(green)
        canvas.setFont("AnekLatin-Regular", 9)
        if s["business"]["is_sample"]:
            canvas.drawRightString(A4[0] - 18 * mm, A4[1] - 13 * mm, SAMPLE)
        canvas.drawString(18 * mm, 11 * mm, "Prepared in Ripple from the business's own records. Not signed and not checked by a CA.")
        canvas.drawRightString(A4[0] - 18 * mm, 11 * mm, f"Page {doc.page}")
        canvas.restoreState()

    def grid(rows: list[list[Paragraph]], widths: list[float], head: bool = True) -> Table:
        table = Table(rows, colWidths=[w * mm for w in widths], repeatRows=int(head), hAlign="LEFT")
        table.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.5, rule), ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (0, -1), 0),
                                   ("RIGHTPADDING", (-1, 0), (-1, -1), 0), ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]
                                  + ([("LINEBELOW", (0, 0), (-1, 0), 1.2, green)] if head else [])))
        return table

    story: list[Any] = [p(s["business"]["name"], title), p(f"Stock statement for {month_name(s['period'])}, as on {long_date(s['as_of'])}")]
    if account:
        story.append(p(f"{account['label']}, interest {percent(account['annual_rate_bps'])} a year"))
    if s["status"] == "FINAL":
        story.append(p("Marked in Ripple as given to the bank."))
    story += [Spacer(1, 10), grid([[p(label, bold if total else body), p(rupees(amount), money_bold if total else money)] for label, amount, total in figures(s)], [124, 50], head=False), Spacer(1, 8)]
    story += [p(text, alert) for text in warnings(s, account)]
    if s["note"]:
        story.append(p(f"Note: {s['note']}"))
    story += [Spacer(1, 34), KeepTogether([grid([[p(f"For {s['business']['name']}"), p("Checked by CA", money)]], [87, 87], head=False)])]
    lines = s["lines"]
    if any(lines.values()):
        story.append(PageBreak())
    if lines["stock"]:
        story += [p("Stock", heading), grid([[p("Item", bold), p("Quantity", money_bold), p("Value", money_bold)]]
                                            + [[p(x["name"]), p(quantity(x), money), p(rupees(x["value_paise"]), money)] for x in lines["stock"]], [94, 40, 40])]
    for name, rows in [("Unpaid suppliers", lines["suppliers"]), (f"Debtors up to {s['debtor_age_days']} days", lines["debtors"]), (f"Debtors older than {s['debtor_age_days']} days, not counted", lines["debtors_old"])]:
        if rows:
            story += [p(name, heading), grid([[p("Name", bold), p("Bill", bold), p("Bill date", bold), p("Days", money_bold), p("Amount", money_bold)]]
                                             + [[p(x["name"]), p(x["number"]), p(long_date(x["invoice_date"])), p(x["age_days"], money), p(rupees(x["amount_paise"]), money)] for x in rows],
                                             [56, 30, 36, 14, 38])]
    out = io.BytesIO()
    SimpleDocTemplate(out, pagesize=A4, leftMargin=18 * mm - 6, rightMargin=18 * mm - 6, topMargin=22 * mm, bottomMargin=20 * mm,
                      title=f"{DRAFT}: stock statement {month_name(s['period'])}", author="Ripple").build(story, onFirstPage=page, onLaterPages=page)
    return out.getvalue()
