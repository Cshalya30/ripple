"""Rupee text for the backend (WhatsApp messages, exports): the Python twin of frontend/src/lib/money.ts.

Both pass the same table, fixtures/inr_cases.json (tests/test_format_inr.py), so an amount reads identically in the
app and in a message. Rules: Indian grouping always, Western digits, whole rupees (half away from zero), the true
minus U+2212, never compact notation or "k". The caller adds the word ("Short by ₹1,39,550").
"""
from __future__ import annotations

MINUS = "−"
LAKH = 100_000_00      # ₹1,00,000 in paise
CRORE = 100 * LAKH

_WORDS = {
    "en": ("lakh", "crore"),
    "kn": ("ಲಕ್ಷ", "ಕೋಟಿ"),
    "hi": ("लाख", "करोड़"),
    "ta": ("லட்சம்", "கோடி"),
}


def _check(paise: object) -> int:
    if isinstance(paise, bool) or not isinstance(paise, int):
        raise TypeError(f"paise must be an int, got {paise!r}")
    return paise


def group_indian(n: int) -> str:
    """1234567 -> '12,34,567' (last three digits, then pairs)."""
    digits = str(abs(n))
    if len(digits) <= 3:
        return digits
    head, tail = digits[:-3], digits[-3:]
    pairs = []
    while len(head) > 2:
        pairs.insert(0, head[-2:])
        head = head[:-2]
    return ",".join([head, *pairs, tail])


def format_paise(paise: int, sign: bool = False) -> str:
    """₹1,45,000 · −₹1,39,550 · +₹50,000 (sign=True)."""
    paise = _check(paise)
    rupees = (abs(paise) + 50) // 100
    body = "₹" + group_indian(rupees)
    if paise < 0 and rupees > 0:
        return MINUS + body
    if sign and paise > 0 and rupees > 0:
        return "+" + body
    return body


def _hundredths(abs_paise: int, unit: int) -> str:
    h = abs_paise * 100 // unit
    whole, frac = divmod(h, 100)
    if frac == 0:
        return group_indian(whole)
    return f"{group_indian(whole)}.{frac:02d}".rstrip("0")


def format_lakh_words(paise: int, lang: str = "en") -> str:
    """₹1.39 lakh · ₹2.4 crore · ₹38,000 below one lakh. Truncated to two decimals, so it never overstates."""
    paise = _check(paise)
    lakh, crore = _WORDS.get(lang, _WORDS["en"])
    a = abs(paise)
    if a >= CRORE:
        body = f"₹{_hundredths(a, CRORE)} {crore}"
    elif a >= LAKH:
        body = f"₹{_hundredths(a, LAKH)} {lakh}"
    else:
        return format_paise(paise)
    return MINUS + body if paise < 0 else body
