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
ASSETS = Path(__file__).resolve().parents[1] / "assets"
FONTS = ASSETS / "fonts"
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
        for name in ("RippleSans-Light", "RippleSans-Regular", "RippleSans-Bold"):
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
    body = ParagraphStyle("body", fontName="RippleSans-Regular", fontSize=10, leading=14, textColor=green, shaping=1)
    bold = ParagraphStyle("bold", parent=body, fontName="RippleSans-Bold")
    money, money_bold = ParagraphStyle("money", parent=body, alignment=TA_RIGHT), ParagraphStyle("money-bold", parent=bold, alignment=TA_RIGHT)
    title = ParagraphStyle("title", parent=bold, fontSize=20, leading=25)
    heading = ParagraphStyle("heading", parent=bold, fontSize=13, leading=18, spaceBefore=16, spaceAfter=4)
    alert = ParagraphStyle("alert", parent=body, textColor=red)

    def p(text: Any, style: ParagraphStyle = body) -> Paragraph:
        return Paragraph(_markup(text), style)

    def page(canvas, doc) -> None:
        canvas.saveState()
        canvas.setFillColor(red)
        canvas.setFont("RippleSans-Bold", 11)
        canvas.drawString(18 * mm, A4[1] - 13 * mm, DRAFT)
        canvas.setFillColor(green)
        canvas.setFont("RippleSans-Regular", 9)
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


def _lakh(paise: int) -> str:
    rupee = paise / 100
    return f"\u20b9{rupee / 1_00_00_000:.2f} cr" if rupee >= 1_00_00_000 else f"\u20b9{f'{rupee / 1_00_000:.1f}'.removesuffix('.0')} L"


def ask_pdf(plan: dict[str, Any], business: dict[str, Any]) -> bytes:
    """Two pages an owner can take to the bank: the year ahead against the limit, then the same months in figures."""
    from reportlab.lib.colors import HexColor
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.pdfgen.canvas import Canvas

    _fonts()
    now, guess, months, limit = plan["now"], plan["guess"], plan["months"], plan["now"]["limit_paise"]
    green, leaf, cream, sand, red, grey, mari = (HexColor(c) for c in ("#0B2E22", "#1E7A4A", "#F6EFDF", "#EAE1CC", "#A8220F", "#4C6055", "#F0AA3A"))
    out = io.BytesIO()
    c = Canvas(out, pagesize=A4)
    c.setTitle("Ready to ask the bank: the next 12 months")
    c.setAuthor("Ripple")
    w, h = A4
    x0, x1 = 18 * mm, w - 18 * mm

    def text(x: float, y: float, value: Any, size: float = 10, font: str = "Regular", colour=green, right: bool = False) -> None:
        c.setFillColor(colour)
        c.setFont(f"RippleSans-{font}", size)
        (c.drawRightString if right else c.drawString)(x, y, str(value))

    def foot(page: int) -> None:
        c.setStrokeColor(HexColor("#C9BD9F"))
        c.line(x0, 17 * mm, x1, 17 * mm)
        c.drawImage(str(ASSETS / "pack" / "logo.png"), x0, 9.6 * mm, width=20 * mm, height=20 * mm * 201 / 720, mask="auto")
        text(x0 + 25 * mm, 11.4 * mm, "Made from the business's own records and the owner's own guesses. Not checked by a bank or a CA.", 8.5, colour=grey)
        text(x1, 11.4 * mm, f"{page} of 2", 8.5, colour=grey, right=True)

    def fit(value: str, size: float, room: float, font: str = "Light") -> float:
        while c.stringWidth(value, f"RippleSans-{font}", size) > room and size > 9:
            size -= 1
        return size

    # page 1: the band, the one number, the year as bars
    c.setFillColor(green)
    c.rect(0, h - 92 * mm, w, 92 * mm, stroke=0, fill=1)
    c.drawImage(str(ASSETS / "pack" / "bank.jpg"), 0, h - 92 * mm, width=w, height=92 * mm)
    name = business["name"] if all(ord(ch) < 0x0900 or ord(ch) > 0x0DFF for ch in business["name"]) else "Our business"
    text(x0, h - 20 * mm, name, 13, "Bold", cream)
    text(x1, h - 20 * mm, long_date(now["as_of"]), 10, colour=cream, right=True)
    if business["is_sample"]:
        text(x1, h - 26 * mm, SAMPLE, 10, "Bold", mari, right=True)
    head = "The next 12 months"
    text(x0, h - 44 * mm, head, 40, "Light", cream)
    if limit is None:
        line = f"Most bank money needed: {_lakh(plan['most']['bank_paise'])}, in {month_name(plan['most']['month'])}."
    elif plan["more_paise"]:
        line = f"We would pass our {_lakh(limit)} limit in {month_name(plan['first_over'])}, and need {_lakh(plan['more_paise'])} more by {month_name(plan['most']['month'])}."
    else:
        line = f"Our {_lakh(limit)} limit is enough. The most we would use is {_lakh(plan['most']['bank_paise'])}, in {month_name(plan['most']['month'])}."
    text(x0, h - 55 * mm, line, fit(line, 13, x1 - x0, "Regular"), colour=cream)
    cells = [("Sales in a month now", _lakh(now["sales_month_paise"])), ("Stock", _lakh(now["stock_paise"])), ("Buyers owe us", _lakh(now["debtors_paise"])),
             ("We owe suppliers", _lakh(now["suppliers_paise"])), ("Bank money in use", _lakh(now["used_paise"]))]
    for i, (label, value) in enumerate(cells):
        x = x0 + i * (x1 - x0) / 5
        text(x, h - 73 * mm, label, 8.5, colour=cream)
        text(x, h - 81 * mm, value, 16, "Light", cream)

    text(x0, h - 108 * mm, "Bank money needed, month by month", 14)
    left, bottom, top, right = x0, h - 200 * mm, h - 124 * mm, x1
    most = max([m["bank_paise"] for m in months] + [limit or 0, 1]) * 1.08
    step = (right - left) / 12
    level = lambda v: bottom + (top - bottom) * v / most  # noqa: E731
    for i, m in enumerate(months):
        bx, bw = left + i * step + 1.5 * mm, step - 3 * mm
        inside = min(m["bank_paise"], limit) if limit is not None else m["bank_paise"]
        c.setFillColor(leaf)
        c.rect(bx, bottom, bw, max(0.4, level(inside) - bottom), stroke=0, fill=1)
        if m["over_paise"]:
            c.setFillColor(red)
            c.rect(bx, level(limit), bw, level(m["bank_paise"]) - level(limit), stroke=0, fill=1)
        text(bx, bottom - 5 * mm, f"{date.fromisoformat(m['month'] + '-01'):%b}", 9, colour=grey)
        up = level(m["bank_paise"])
        clash = limit is not None and up - 1 < level(limit) < up + 6 * mm and not m["over_paise"]  # the number would sit on the dashed line
        text(bx + 1.5 * mm if clash else bx, up - 5 * mm if clash else up + 1.6 * mm, f"{m['bank_paise'] / 1_00_00_000:.1f}", 8.5, colour=cream if clash else green)
    if limit is not None:
        c.setStrokeColor(green)
        c.setDash(4, 3)
        c.line(left, level(limit), right, level(limit))
        c.setDash()
        text(left, top + 9 * mm, f"Dashed line: our limit today, {_lakh(limit)}. Amounts in lakh rupees.", 9, colour=grey)
    text(x0, h - 222 * mm, "What this is worked out from", 14)
    for i, (label, was, then) in enumerate([("Sales growth over the year", "", f"{guess['growth_pct']}%"), ("Buyers pay after", f"{now['buyer_days']} days now", f"{guess['buyer_days']} days"),
                                            ("Stock kept for", f"{now['stock_days']} days now", f"{guess['stock_days']} days"), ("Suppliers paid after", f"{now['supplier_days']} days now", f"{guess['supplier_days']} days")]):
        x = x0 + i * (x1 - x0) / 4
        text(x, h - 231 * mm, label, 9, colour=grey)
        text(x, h - 240 * mm, then, 18, "Light")
        text(x, h - 246 * mm, was, 9, colour=grey)
    foot(1)
    c.showPage()

    # page 2: every month in figures, then the sums in words
    text(x0, h - 28 * mm, "Month by month", 34, "Light")
    if business["is_sample"]:
        text(x1, h - 24 * mm, SAMPLE, 10, "Bold", red, right=True)
    heads = ["Month", "Sales", "Stock", "Buyers owe", "We owe", "Bank money", "Over limit"]
    edges = [x0, *(x0 + 24 * mm + (k + 1) * (x1 - x0 - 24 * mm) / 6 for k in range(6))]
    y = h - 40 * mm
    for k, label in enumerate(heads):
        text(edges[k], y, label, 9, "Bold", right=k > 0)
    y -= 3 * mm
    for i, m in enumerate(months):
        if i % 2 == 0:
            c.setFillColor(sand)
            c.rect(x0 - 2 * mm, y - 7 * mm, x1 - x0 + 4 * mm, 8 * mm, stroke=0, fill=1)
        row = [f"{date.fromisoformat(m['month'] + '-01'):%b %Y}", *(rupees(m[k]) for k in ("sales_paise", "stock_paise", "debtors_paise", "suppliers_paise", "bank_paise")), rupees(m["over_paise"]) if m["over_paise"] else ""]
        for k, value in enumerate(row):
            text(edges[k], y - 4.6 * mm, value, 9, colour=red if k == 6 else green, right=k > 0)
        y -= 8 * mm
    y -= 12 * mm
    text(x0, y, "Two things a bank looks at", 14)
    for label, was, then in [("Stock and money owed to us, for every \u20b91 we owe soon", plan["cover_now"], plan["cover_then"]), ("Days buyers take to pay", now["buyer_days"], guess["buyer_days"])]:
        y -= 8 * mm
        text(x0, y, label, 10)
        text(x1, y, f"{was} now, {then} after 12 months", 10, right=True)
    y -= 16 * mm
    text(x0, y, "How the sums work", 14)
    for line in ["Money tied up in a month = stock + what buyers owe - what we owe suppliers.",
                 "Bank money needed = money tied up - our own money in the business today. Profit is not counted.",
                 f"Sales in a month now = bills made in the last 90 days, shared over 3 months ({now['bills']} bills).",
                 "Growth is spread evenly over the year. Amounts are shown to the nearest rupee.", "The figures are guesses about the future, not promises."]:
        y -= 7 * mm
        text(x0, y, line, 9.5, colour=grey)
    foot(2)
    c.save()
    return out.getvalue()
