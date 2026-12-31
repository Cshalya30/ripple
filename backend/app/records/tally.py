"""Reads three TallyPrime reports: Bills Receivable, Bills Payable and Stock Summary, in Excel (.xlsx, or the HTML that is sometimes
saved as .xls) and XML.

Nothing is saved here and nothing is dropped in silence. Every line of the file ends up in exactly one of three places: `rows` (understood),
`left_out` (not understood, or not something to import, each with a reason), or the headings and total, which are checked against the rows.

The layouts, and where each was learnt, are in docs/TALLY.md. They have not been tested on a real factory's file.
"""
from __future__ import annotations

import io
import re
import zipfile
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from html.parser import HTMLParser
from typing import Any, Iterator, Literal

from defusedxml import ElementTree
from defusedxml.common import DefusedXmlException

Report = Literal["RECEIVABLE", "PAYABLE", "STOCK"]

MAX_BYTES = 8 * 1024 * 1024
MAX_UNPACKED = 64 * 1024 * 1024  # an .xlsx is a zip: a tiny file can unpack to something huge
MAX_LINES = 20_000
MAX_COLUMNS = 40
MAX_PAISE = 10**14
MAX_CELL = 500  # longer text in one cell is cut; no name, number or date in Tally comes near it
MAX_NUMBER = 60  # nothing longer is an amount or a quantity, and the patterns below would be slow on it


class TallyError(ValueError):
    """The whole file cannot be read. `code` has a sentence in the app."""

    def __init__(self, code: str, **details: Any):
        self.code = code
        self.details = details
        super().__init__(code)


@dataclass
class TallyFile:
    report: Report
    format: Literal["XLSX", "HTML", "XML"]
    company: str | None = None
    period: str | None = None
    rows: list[dict[str, Any]] = field(default_factory=list)
    left_out: list[dict[str, Any]] = field(default_factory=list)
    file_total_paise: int | None = None
    lines: int = 0
    columns: list[dict[str, Any]] = field(default_factory=list)  # each heading in the file, and the field it was read as

    @property
    def total_paise(self) -> int:
        return sum(row["value_paise" if self.report == "STOCK" else "amount_paise"] or 0 for row in self.rows)

    def leave(self, line: int, text: str, reason: str) -> None:
        self.left_out.append({"line": line, "text": " ".join(text.split())[:200], "reason": reason})


# ------------------------------------------------------------------ values

MONTHS = {m: i + 1 for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"])}
_DATE_WORD = re.compile(r"^(\d{1,2})[-\s/.]+([A-Za-z]{3,9})[-\s/.,]+(\d{2}|\d{4})$")
_DATE_ISO = re.compile(r"^(\d{4})-(\d{1,2})-(\d{1,2})(?:[T ]00:00(?::00)?)?$")
_DATE_NUM = re.compile(r"^(\d{1,2})[-/.](\d{1,2})[-/.](\d{2}|\d{4})$")
_NUMBER = re.compile(r"^\d[\d,]*(?:\.\d+)?$|^\.\d+$")


def read_date(value: Any) -> date | None:
    """None when it is not a date. Tally prints two-digit years up to 2099, so 26 is always 2026. Numbers are read day first."""
    if isinstance(value, datetime):
        value = value.date()
    if isinstance(value, date):
        return value if 1990 <= value.year <= 2100 else None
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return date(1899, 12, 30) + timedelta(days=int(value)) if 32_874 <= value <= 73_050 and value == int(value) else None  # Excel day number, 1990 to 2099
    text = str(value or "").strip()
    try:
        if m := _DATE_WORD.match(text):
            month = MONTHS.get(m[2][:3].lower())
            found = date(_year(m[3]), month, int(m[1])) if month else None
        elif m := _DATE_ISO.match(text):
            found = date(int(m[1]), int(m[2]), int(m[3]))
        elif m := _DATE_NUM.match(text):
            found = date(_year(m[3]), int(m[2]), int(m[1]))
        else:
            return None
    except ValueError:
        return None
    return found if found and 1990 <= found.year <= 2100 else None


def _year(text: str) -> int:
    return int(text) + 2000 if len(text) == 2 else int(text)


def read_amount(value: Any, number_format: str = "") -> tuple[int, str] | None:
    """(paise, side) with side 'DR', 'CR' or '' when the file does not say. A minus sign stays on the paise. None when it is not an amount."""
    side = ""
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (int, float, Decimal)):
        text = str(value)
        for name in ("DR", "CR"):
            if re.search(rf'"\s*{name}\s*"', number_format[:MAX_NUMBER], re.IGNORECASE):
                side = name
    else:
        text = str(value).strip()
        if len(text) > MAX_NUMBER:
            return None
        if m := re.search(r"\s*\b(dr|cr)\.?$", text, re.IGNORECASE):
            side, text = m[1].upper(), text[: m.start()]
    text = re.sub(r"^(?:₹|rs\.?|inr)\s*", "", text.strip(), flags=re.IGNORECASE)
    negative = False
    if text.startswith("(-)"):
        negative, text = True, text[3:]
    elif text.startswith("(") and text.endswith(")"):
        negative, text = True, text[1:-1]
    elif text[:1] in "-−":
        negative, text = True, text[1:]
    text = re.sub(r"^(?:₹|rs\.?|inr)\s*", "", text.strip(), flags=re.IGNORECASE)
    if not isinstance(value, (int, float, Decimal)) and not _NUMBER.match(text):
        return None
    try:
        amount = Decimal(text.replace(",", ""))
        if not amount.is_finite():
            return None
        paise = int((amount * 100).quantize(Decimal(1), rounding=ROUND_HALF_UP))
    except (InvalidOperation, ValueError):
        return None
    if abs(paise) > MAX_PAISE:
        return None
    return (-paise if negative else paise), side


UNITS = {"kg": "kg", "kgs": "kg", "kilogram": "kg", "kilograms": "kg", "g": "g", "gm": "g", "gms": "g", "grams": "g", "l": "L", "ltr": "L", "ltrs": "L", "litre": "L",
         "litres": "L", "ml": "ml", "m": "m", "mtr": "m", "mtrs": "m", "meter": "m", "metre": "m", "metres": "m", "nos": "pc", "no": "pc", "pc": "pc", "pcs": "pc",
         "piece": "pc", "pieces": "pc", "box": "box", "boxes": "box"}


def read_quantity(value: Any, number_format: str = "") -> tuple[Decimal, str] | str:
    """(quantity, unit), or the reason it cannot be read. Tally writes "4,000.000 kg", or a number whose Excel format carries the unit."""
    unit = ""
    if isinstance(value, bool) or value is None or value == "":
        return "NO_QUANTITY"
    if isinstance(value, (int, float)):
        text = str(value)
        if m := re.search(r'"\s*([^"]*[A-Za-z][^"]*)\s*"', number_format[:MAX_NUMBER]):
            unit = m[1].strip()
        text = f"{text} {unit}"
    else:
        text = str(value).strip()
        if len(text) > MAX_NUMBER:
            return "BAD_QUANTITY"
    m = re.match(r"^(\(-\)|-|−)?\s*(\d[\d,]*(?:\.\d+)?|\.\d+)\s*(.*)$", text)
    if not m:
        return "BAD_QUANTITY"
    if re.search(r"\d", m[3]):
        return "TWO_UNITS"
    number = Decimal(m[2].replace(",", ""))
    if number > 10**12:
        return "BAD_QUANTITY"
    return (-number if m[1] else number), m[3].strip()[:20]


# ------------------------------------------------------------------ opening the file

def parse_tally(report: Report, data: bytes, fix: dict[int, str] | None = None) -> TallyFile:
    """`fix` is what the owner chose for a column: {column number: field, or "" to leave it out}."""
    fix = fix or {}
    if not data:
        raise TallyError("TALLY_EMPTY")
    if len(data) > MAX_BYTES:
        raise TallyError("TALLY_TOO_LARGE", max_mb=MAX_BYTES // (1024 * 1024))
    if data[:4] == b"PK\x03\x04":
        out = _from_grid(report, "XLSX", _xlsx_sheets(data), fix)
    elif data[:8] == b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1":
        raise TallyError("TALLY_OLD_EXCEL")
    else:
        text = _decode(data)
        head = text.lstrip()[:2000].lower()
        if "<html" in head or "<table" in head:
            out = _from_grid(report, "HTML", [_html_grid(text)], fix)
        elif head.startswith("<"):
            out = _from_xml(report, text)
        else:
            raise TallyError("TALLY_NOT_RECOGNISED")
    if not out.rows and not out.left_out:
        raise TallyError("TALLY_NO_ROWS")
    out.left_out.sort(key=lambda item: item["line"])
    return out


def _decode(data: bytes) -> str:
    """Tally writes UTF-8, or UTF-16 that often has no byte order mark."""
    if data[:2] in (b"\xff\xfe", b"\xfe\xff"):
        encoding = "utf-16"
    elif data[1:2] == b"\x00":
        encoding = "utf-16-le"
    elif data[:1] == b"\x00":
        encoding = "utf-16-be"
    else:
        encoding = "utf-8-sig"
    try:
        return data.decode(encoding)
    except UnicodeDecodeError:
        try:
            return data.decode("cp1252")
        except UnicodeDecodeError as exc:
            raise TallyError("TALLY_NOT_RECOGNISED") from exc


Cell = tuple[Any, str]  # value, Excel number format
_CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")


def _clean(value: Any) -> Any:
    """Text without control characters and never endless; anything else as it is."""
    return _CONTROL.sub(" ", value[:MAX_CELL]) if isinstance(value, str) else value


def _xlsx_sheets(data: bytes) -> list[list[tuple[int, list[Cell]]]]:
    from openpyxl import load_workbook
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            if sum(item.file_size for item in archive.infolist()) > MAX_UNPACKED:
                raise TallyError("TALLY_TOO_LARGE", max_mb=MAX_BYTES // (1024 * 1024))
        book = load_workbook(io.BytesIO(data), read_only=True, data_only=True)
        sheets, lines = [], 0
        for sheet in book.worksheets:
            sheet.reset_dimensions()
            grid = []
            for number, row in enumerate(sheet.iter_rows(max_col=MAX_COLUMNS), start=1):
                lines += 1
                if lines > MAX_LINES:
                    raise TallyError("TALLY_TOO_MANY_ROWS", max_rows=MAX_LINES)
                grid.append((number, [(_clean(cell.value), getattr(cell, "number_format", "") or "") for cell in row]))
            sheets.append(grid)
        book.close()
        return sheets
    except TallyError:
        raise
    except Exception as exc:  # openpyxl raises many kinds for a damaged workbook
        raise TallyError("TALLY_DAMAGED") from exc


class _Tables(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.rows: list[list[str]] = []
        self.open = False

    def handle_starttag(self, tag: str, attrs: Any) -> None:
        if tag == "tr":
            self.rows.append([])
        elif tag in ("td", "th"):
            if not self.rows:
                self.rows.append([])
            self.rows[-1].append("")
            self.open = True

    def handle_endtag(self, tag: str) -> None:
        if tag in ("td", "th", "tr"):
            self.open = False

    def handle_data(self, data: str) -> None:
        if self.open:
            self.rows[-1][-1] += data


def _html_grid(text: str) -> list[tuple[int, list[Cell]]]:
    parser = _Tables()
    parser.feed(text)
    if len(parser.rows) > MAX_LINES:
        raise TallyError("TALLY_TOO_MANY_ROWS", max_rows=MAX_LINES)
    return [(n, [(" ".join(_clean(cell).split()), "") for cell in row[:MAX_COLUMNS]]) for n, row in enumerate(parser.rows, start=1)]


# ------------------------------------------------------------------ Excel

def _norm(value: Any) -> str:
    return re.sub(r"[^a-z0-9]+", " ", str(value).lower().replace("'", "").replace("’", "")).strip() if isinstance(value, str) else ""


def _blank(value: Any) -> bool:
    return value is None or (isinstance(value, str) and not value.strip())


def _row_text(cells: list[Cell]) -> str:
    return " | ".join(v.strftime("%d-%b-%Y") if isinstance(v, (date, datetime)) else str(v).strip() for v, _ in cells if not _blank(v))


BILL_HEADINGS = {
    "date": lambda h: h in ("date", "bill date", "invoice date", "voucher date"),
    "ref": lambda h: h.startswith(("ref", "bill no", "bill ref", "bill name", "invoice no", "voucher no")),
    "party": lambda h: "party" in h or h in ("name", "customer", "supplier", "particulars", "ledger"),
    "amount": lambda h: h.startswith(("pending", "closing", "outstanding", "balance")) or h == "amount",
    "due": lambda h: h.startswith("due"),
}


def _bill_columns(cells: list[Cell], fix: dict[int, str]) -> dict[str, int] | None:
    found: dict[str, int] = {name: index for index, name in fix.items() if name in BILL_HEADINGS}
    for index, (value, _) in enumerate(cells):
        if index in fix:
            continue
        heading = _norm(value)
        for name, test in BILL_HEADINGS.items():
            if heading and name not in found and test(heading):
                found[name] = index
                break
    return found if {"date", "party", "amount"} <= found.keys() else None


def _has_headings(cells: list[Cell], fix: dict[int, str]) -> bool:
    """A chosen column only counts on the line of headings: the line where it has a name."""
    return bool(fix) and all(i < len(cells) and isinstance(cells[i][0], str) and not _blank(cells[i][0]) for i in fix)


def _from_grid(report: Report, fmt: Literal["XLSX", "HTML"], sheets: list[list[tuple[int, list[Cell]]]], fix: dict[int, str]) -> TallyFile:
    for number, grid in enumerate(sheets, start=1):
        for index, (_, cells) in enumerate(grid[:40]):
            headings = [_norm(v) for v, _ in cells]
            columns = _bill_columns(cells, fix if _has_headings(cells, fix) else {})
            stock = _stock_columns(grid, index)
            if stock:
                stock |= {name: i for i, name in fix.items() if name in stock}
            if columns is None and stock is None:
                continue
            is_stock = columns is None
            if is_stock != (report == "STOCK"):
                raise TallyError("TALLY_WRONG_REPORT", expected=report, found="STOCK" if is_stock else "BILLS")
            out = TallyFile(report=report, format=fmt)
            _read_title(out, grid[:index])
            body = grid[index + 1:]
            out.lines = len(body)
            if is_stock:
                _read_stock_rows(out, body, stock)
            else:
                if "ref" not in columns:
                    columns["ref"] = next((i for i, h in enumerate(headings) if h in ("no", "number")), -1)
                _read_bill_rows(out, body, columns)
            used = {i: name for name, i in (stock if is_stock else columns).items() if i >= 0}
            above = [[_blank(v) for v, _ in row] for _, row in grid[max(0, index - 3): index]]  # Tally prints "Particulars" a line or two higher
            for i, (value, _) in enumerate(cells):
                heading = value if not _blank(value) else next((grid[index - k][1][i][0] for k in range(1, len(above) + 1) if i < len(grid[index - k][1]) and not _blank(grid[index - k][1][i][0])), None)
                sample = next((_row_text([row[i]]) for _, row in body[:12] if i < len(row) and not _blank(row[i][0])), "")
                if (i in used or not _blank(value)) and heading is not None:
                    out.columns.append({"index": i, "heading": " ".join(str(heading).split())[:60], "field": used.get(i), "sample": sample[:40]})
            for other, rest in enumerate(sheets, start=1):  # one report is one sheet: what is on the others is shown, not read
                for line, row in rest if other != number else ():
                    if text := _row_text(row):
                        out.leave(line, f"Sheet {other}: {text}", "OTHER_SHEET")
            return out
    raise TallyError("TALLY_NO_HEADINGS", expected=report)


def _read_title(out: TallyFile, above: list[tuple[int, list[Cell]]]) -> None:
    """Company name, period and, when it is printed, the name of the report."""
    texts = [str(v).strip() for _, cells in above for v, _ in cells if isinstance(v, str) and v.strip()]
    if texts:
        out.company = texts[0][:120]
    for text in texts:
        name = _norm(text)
        if re.search(r"\d\D+to\D+\d", text, re.IGNORECASE):
            out.period = text[:80]
        other = {"bills receivable": "RECEIVABLE", "bills payable": "PAYABLE", "stock summary": "STOCK"}.get(name)
        if other and other != out.report:
            raise TallyError("TALLY_WRONG_REPORT", expected=out.report, found=other)


TOTAL_WORDS = ("total", "grand total", "sub total")


def _read_bill_rows(out: TallyFile, body: list[tuple[int, list[Cell]]], columns: dict[str, int]) -> None:
    def cell(cells: list[Cell], name: str) -> Cell:
        index = columns.get(name, -1)
        return cells[index] if 0 <= index < len(cells) else (None, "")

    found: list[dict[str, Any]] = []
    party, heading = "", 0
    for number, cells in body:
        text = _row_text(cells)
        if not text:
            continue
        (raw_date, _), (raw_ref, _), (raw_party, _), (raw_amount, amount_format), (raw_due, _) = (cell(cells, k) for k in ("date", "ref", "party", "amount", "due"))
        first = next((v for v, _ in cells if not _blank(v)), None)
        name = "" if _blank(raw_party) else " ".join(str(raw_party).split())
        amount = read_amount(raw_amount, amount_format)
        if not found and _blank(raw_date) and all(isinstance(v, str) and read_amount(v) is None for v, _ in cells if not _blank(v)) and _norm(first) in ("amount", "by days", "no", "days"):
            continue  # second line of the headings: "Amount", "by days"
        if _norm(first) in TOTAL_WORDS or (_blank(raw_date) and _blank(raw_ref) and not name and amount is not None):
            if amount is not None:
                out.file_total_paise = abs(amount[0])  # the last total printed is the grand total
            continue
        if isinstance(first, str) and sum(not _blank(v) for v, _ in cells) == 1:
            party, heading = " ".join(first.split()), number  # a name on its own line, with that party's bills under it
            out.leave(number, text, "NOT_A_BILL")
            continue
        if _blank(raw_date) and _blank(raw_ref) and _blank(raw_amount):
            out.leave(number, text, "NOT_A_BILL")
            continue
        if not name and heading:  # the first bill under a name printed on its own line: that line has now been used
            out.left_out = [x for x in out.left_out if x["line"] != heading]
        heading = 0
        party = name or party
        found.append({"line": number, "text": text, "date": raw_date, "ref": raw_ref, "party": party, "amount": raw_amount, "read": amount, "due": raw_due})
    _finish_bills(out, found)


def _finish_bills(out: TallyFile, found: list[dict[str, Any]]) -> None:
    """Which side is "owed" differs: XML gives receivables as minus and payables as plus; Excel often gives plain numbers. The side printed (Dr, Cr)
    wins, then the XML rule, and for plain Excel numbers the sign that most of the lines have."""
    owed_side = "DR" if out.report == "RECEIVABLE" else "CR"
    plain = [row["read"][0] for row in found if row["read"] and not row["read"][1] and row["read"][0]]
    if out.format == "XML":
        owed_sign = -1 if out.report == "RECEIVABLE" else 1
        if plain and all((p > 0) != (owed_sign > 0) for p in plain):
            raise TallyError("TALLY_WRONG_REPORT", expected=out.report, found="PAYABLE" if out.report == "RECEIVABLE" else "RECEIVABLE")
    else:
        owed_sign = -1 if sum(p < 0 for p in plain) > sum(p > 0 for p in plain) else 1
    seen: set[tuple[str, str]] = set()
    for row in found:
        when, due = read_date(row["date"]), read_date(row["due"])
        ref = "" if _blank(row["ref"]) else " ".join(str(int(row["ref"]) if isinstance(row["ref"], float) and row["ref"].is_integer() else row["ref"]).split())[:60]
        reason = None
        if not row["party"]:
            reason = "NO_PARTY"
        elif _blank(row["amount"]):
            reason = "NO_AMOUNT"
        elif row["read"] is None:
            reason = "BAD_AMOUNT"
        elif row["read"][0] == 0:
            reason = "ZERO_AMOUNT"
        elif (row["read"][1] != owed_side) if row["read"][1] else ((row["read"][0] > 0) != (owed_sign > 0)):
            reason = "ADVANCE"
        elif when is None:
            reason = "NO_DATE" if _blank(row["date"]) else "BAD_DATE"
        elif due is None and not _blank(row["due"]):
            reason = "BAD_DUE_DATE"
        elif due is not None and due < when:
            reason = "DUE_BEFORE_BILL"
        if reason is None:
            ref = ref or f"No number {when.isoformat()}"
            key = (row["party"].casefold(), ref.casefold())
            if key in seen:
                reason = "DUPLICATE"
            seen.add(key)
        if reason:
            out.leave(row["line"], row["text"], reason)
            continue
        out.rows.append({"line": row["line"], "party": row["party"][:120], "number": ref, "date": when.isoformat(), "due_date": (due or when).isoformat(),
                         "no_due_date": due is None, "amount_paise": abs(row["read"][0])})


def _stock_columns(grid: list[tuple[int, list[Cell]]], index: int) -> dict[str, int] | None:
    """The closing Quantity, Rate and Value: the last set on the line when opening, inwards and outwards are shown too."""
    headings = [_norm(v) for v, _ in grid[index][1]]
    last = lambda *names: max((i for i, h in enumerate(headings) if h in names), default=-1)  # noqa: E731
    quantity, value = last("quantity", "closing quantity", "qty"), last("value", "closing value", "amount")
    if quantity < 0 or value < quantity:
        return None
    name = 0
    for _, cells in grid[max(0, index - 3): index + 1]:
        for i, (v, _) in enumerate(cells):
            if _norm(v) in ("particulars", "name of item", "item", "item name", "stock item", "name"):
                name = i
    return {"name": name, "quantity": quantity, "value": value}


def _read_stock_rows(out: TallyFile, body: list[tuple[int, list[Cell]]], columns: dict[str, int]) -> None:
    items = []
    for number, cells in body:
        text = _row_text(cells)
        if not text:
            continue
        get = lambda key: cells[columns[key]] if columns[key] < len(cells) else (None, "")  # noqa: E731
        name, (quantity, quantity_format), (value, value_format) = get("name")[0], get("quantity"), get("value")
        amount = read_amount(value, value_format)
        if _norm(name) in TOTAL_WORDS:
            out.file_total_paise = abs(amount[0]) if amount else None
            continue
        items.append({"line": number, "text": text, "name": "" if _blank(name) else " ".join(str(name).split()), "quantity": quantity, "format": quantity_format,
                      "value": value, "read": amount})
    _finish_stock(out, items)


def _finish_stock(out: TallyFile, items: list[dict[str, Any]]) -> None:
    held_sign = -1 if out.format == "XML" else 1  # XML gives stock you hold as minus
    for item in items:
        amount = item["read"]
        item["paise"] = None if amount is None else (abs(amount[0]) if amount[1] == "DR" else amount[0] * held_sign)
    groups = _group_lines(items)
    seen: set[str] = set()
    for i, item in enumerate(items):
        quantity = read_quantity(item["quantity"], item["format"])
        reason = None
        if not item["name"]:
            reason = "NO_NAME"
        elif i in groups:
            reason = "GROUP_TOTAL"
        elif _blank(item["quantity"]) and _blank(item["value"]):
            reason = "NOTHING_IN_STOCK"
        elif isinstance(quantity, str):
            reason = quantity
        elif quantity[0] < 0 or (item["paise"] or 0) < 0:
            reason = "BELOW_ZERO"
        elif not _blank(item["value"]) and item["paise"] is None:
            reason = "BAD_AMOUNT"
        elif item["name"].casefold() in seen:
            reason = "DUPLICATE"
        if reason:
            out.leave(item["line"], item["text"], reason)
            continue
        seen.add(item["name"].casefold())
        out.rows.append({"line": item["line"], "name": item["name"][:120], "quantity": format(quantity[0].normalize(), "f"), "unit": quantity[1], "value_paise": item["paise"],
                         "no_value": item["paise"] is None})


def _group_lines(items: list[dict[str, Any]]) -> set[int]:
    """Lines that are the total of the lines under them. Tally prints a stock group above its items; counting both would double the stock.
    Working up from the bottom, a line is a group when the lines that follow it (whole groups counted once) add up to it exactly. If it prints a
    quantity, those have to add up as well, in one unit."""
    amounts = [read_quantity(item["quantity"], item["format"]) for item in items]
    groups: set[int] = set()
    tops: list[int] = []  # lines not yet inside a group, nearest first
    for i in range(len(items) - 1, -1, -1):
        total, absorbed, quantity = 0, 0, Decimal(0)
        target = items[i]["paise"]
        if target:
            for n, j in enumerate(tops[:2_000], start=1):
                total += items[j]["paise"] or 0
                own, other = amounts[i], amounts[j]
                same_unit = isinstance(own, tuple) and isinstance(other, tuple) and own[1] == other[1]
                quantity += other[0] if same_unit else Decimal("NaN")
                if total == target and (_blank(items[i]["quantity"]) or (same_unit and quantity == own[0])):
                    absorbed = n
                    break
                if (items[j]["paise"] or 0) < 0 or total > target:
                    break
        if absorbed:
            groups.add(i)
            tops = tops[absorbed:]
        tops.insert(0, i)
    return groups


# ------------------------------------------------------------------ XML

_BAD_REFERENCE = re.compile(r"&#(?:x([0-9a-fA-F]{1,8})|(\d{1,8}));")  # a longer one is left for the XML reader to refuse


def _clean_reference(match: "re.Match[str]") -> str:
    """Tally writes references to control characters (such as &#4;), which XML does not allow."""
    code = int(match[1], 16) if match[1] else int(match[2])
    legal = code in (9, 10, 13) or 32 <= code <= 0xD7FF or 0xE000 <= code <= 0xFFFD or 0x10000 <= code <= 0x10FFFF
    return match[0] if legal else " "


def _elements(text: str) -> Iterator[tuple[str, str]]:
    text = re.sub(r"^\s*<\?xml[^>]*\?>", "", text)
    text = _CONTROL.sub(" ", _BAD_REFERENCE.sub(_clean_reference, text))
    try:
        root = ElementTree.fromstring(text, forbid_dtd=True)
    except (DefusedXmlException, ElementTree.ParseError, ValueError) as exc:
        raise TallyError("TALLY_DAMAGED") from exc
    if root.tag.upper() != "ENVELOPE":
        raise TallyError("TALLY_NOT_RECOGNISED")
    for element in root.iter():
        yield str(element.tag).upper(), " ".join((element.text or "").split())[:MAX_CELL]


def _from_xml(report: Report, text: str) -> TallyFile:
    out = TallyFile(report=report, format="XML")
    elements = list(_elements(text))
    tags = {tag for tag, _ in elements}
    if "LINEERROR" in tags or ("STATUS" in tags and not tags & {"BILLFIXED", "DSPACCNAME"}):
        raise TallyError("TALLY_SAYS_ERROR")
    if not tags & {"BILLFIXED", "DSPACCNAME"}:
        raise TallyError("TALLY_NO_ROWS" if tags == {"ENVELOPE"} else "TALLY_NOT_RECOGNISED")
    if ("DSPACCNAME" in tags) != (report == "STOCK"):
        raise TallyError("TALLY_WRONG_REPORT", expected=report, found="STOCK" if "DSPACCNAME" in tags else "BILLS")
    start = "DSPACCNAME" if report == "STOCK" else "BILLFIXED"
    records: list[dict[str, str]] = []
    for tag, value in elements:
        if tag == start:
            records.append({})
        elif records and value:
            records[-1].setdefault(tag, value)
        elif value and tag in ("BILLCL", "BILLREF", "BILLPARTY", "DSPDISPNAME"):
            out.leave(0, f"{tag}: {value}", "NOT_A_BILL")
    if len(records) > MAX_LINES:
        raise TallyError("TALLY_TOO_MANY_ROWS", max_rows=MAX_LINES)
    out.lines = len(records)
    names = {"DSPDISPNAME": "name", "DSPCLQTY": "quantity", "DSPCLAMTA": "value"} if report == "STOCK" else {"BILLDATE": "date", "BILLREF": "ref", "BILLPARTY": "party", "BILLCL": "amount", "BILLDUE": "due"}
    out.columns = [{"index": i, "heading": tag, "field": key, "sample": next((r[tag] for r in records if tag in r), "")[:40]} for i, (tag, key) in enumerate(names.items()) if any(tag in r for r in records)]
    if report == "STOCK":
        _finish_stock(out, [{"line": n, "text": " | ".join(r.values()), "name": r.get("DSPDISPNAME", ""), "quantity": r.get("DSPCLQTY", ""), "format": "",
                             "value": r.get("DSPCLAMTA", ""), "read": read_amount(r.get("DSPCLAMTA", ""))} for n, r in enumerate(records, start=1)])
    else:
        _finish_bills(out, [{"line": n, "text": " | ".join(r.values()) or "(empty)", "date": r.get("BILLDATE", ""), "ref": r.get("BILLREF", ""), "party": r.get("BILLPARTY", ""),
                             "amount": r.get("BILLCL", ""), "read": read_amount(r.get("BILLCL", "")), "due": r.get("BILLDUE", "")} for n, r in enumerate(records, start=1)])
    return out
