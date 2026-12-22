"""The morning message: once a day, at the time each business chose, run the forecast and save what it says in English, Kannada and Hindi.

Ripple only writes it. A person opens it and presses send. The amounts, dates and names come from the engine run (`answers.py`); this module
only words them, so a message can never say something the screens do not.

The Kannada and Hindi must be read by a fluent speaker before real use.
"""
from __future__ import annotations

import json
import logging
import re
import threading
from datetime import date, datetime, timedelta
from typing import Any
from urllib.parse import quote

from ..core.db import IST, insert, now_iso, query, query_one, today, tx
from . import answers, runs
from .messages import rupees

log = logging.getLogger("ripple")

LANGUAGES = ("en", "kn", "hi")
TIME = re.compile(r"([01]\d|2[0-3]):[0-5]\d")
CHECK_EVERY_S = 20
KEEP_DAYS = 60

DAYS = {
    "en": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
    "kn": ["ಸೋಮವಾರ", "ಮಂಗಳವಾರ", "ಬುಧವಾರ", "ಗುರುವಾರ", "ಶುಕ್ರವಾರ", "ಶನಿವಾರ", "ಭಾನುವಾರ"],
    "hi": ["सोमवार", "मंगलवार", "बुधवार", "गुरुवार", "शुक्रवार", "शनिवार", "रविवार"],
}
MONTHS = {
    "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
    "kn": ["ಜನವರಿ", "ಫೆಬ್ರವರಿ", "ಮಾರ್ಚ್", "ಏಪ್ರಿಲ್", "ಮೇ", "ಜೂನ್", "ಜುಲೈ", "ಆಗಸ್ಟ್", "ಸೆಪ್ಟೆಂಬರ್", "ಅಕ್ಟೋಬರ್", "ನವೆಂಬರ್", "ಡಿಸೆಂಬರ್"],
    "hi": ["जनवरी", "फ़रवरी", "मार्च", "अप्रैल", "मई", "जून", "जुलाई", "अगस्त", "सितंबर", "अक्टूबर", "नवंबर", "दिसंबर"],
}

SAY: dict[str, dict[str, str]] = {
    "en": {
        "over_limit": "Good morning. On {day} you will be {over} over your bank limit.",
        "over_limit_today": "Good morning. Today you are {over} over your bank limit.",
        "short": "Good morning. On {day} you will be short by {over}.",
        "short_today": "Good morning. Today you are short by {over}.",
        "clear": "Good morning. You stay inside your bank limit until {until}.",
        "clear_cash": "Good morning. Your money lasts until {until}.",
        "tightest": "The tightest day is {day}, with {room} left.",
        "cash": "Cash", "chase": "Chase", "hold": "Hold", "and": "and",
        "cash_do": "Arrange {amount} by {day}.",
        "chase_late": "Call {party} today. They owe {amount} and usually pay {days} days late.",
        "chase_one": "Call {party} today. They owe {amount}. You need it by {day}.",
        "chase_early": "Ask {party} for {amount} by {day}. The bill is due only on {due}.",
        "chase_many": "Call {parties} today. You need {amount} from them by {day}.",
        "hold_pay": "Buy the {what} on {day}.", "hold_take": "Take the {what} on {day}.", "goods": "goods on {number}",
        "slip": "Order {order} leaves {days} days later.", "slip_one": "Order {order} leaves 1 day later.", "no_slip": "No order slips.",
        "stuck": "Order {order} would not leave in the days checked.",
        "end3": "Any one of these is enough.", "end2": "Either one of these is enough.", "end1": "This alone is enough.",
        "end0": "No single step Ripple tried is enough. Speak to your bank and your CA today.",
        "again": "After that the limit breaks again on {day}.",
    },
    "kn": {
        "over_limit": "ನಮಸ್ಕಾರ. {day} ನಿಮ್ಮ ಖಾತೆ ಬ್ಯಾಂಕ್ ಮಿತಿಯನ್ನು {over} ಮೀರುತ್ತದೆ.",
        "over_limit_today": "ನಮಸ್ಕಾರ. ಇಂದು ನಿಮ್ಮ ಖಾತೆ ಬ್ಯಾಂಕ್ ಮಿತಿಯನ್ನು {over} ಮೀರಿದೆ.",
        "short": "ನಮಸ್ಕಾರ. {day} {over} ಕಡಿಮೆ ಬೀಳುತ್ತದೆ.",
        "short_today": "ನಮಸ್ಕಾರ. ಇಂದು {over} ಕಡಿಮೆ ಇದೆ.",
        "clear": "ನಮಸ್ಕಾರ. {until} ವರೆಗೆ ನೀವು ಬ್ಯಾಂಕ್ ಮಿತಿಯೊಳಗೆ ಇದ್ದೀರಿ.",
        "clear_cash": "ನಮಸ್ಕಾರ. {until} ವರೆಗೆ ಹಣ ಸಾಕಾಗುತ್ತದೆ.",
        "tightest": "ಅತ್ಯಂತ ಬಿಗಿ ದಿನ {day}, {room} ಉಳಿಯುತ್ತದೆ.",
        "cash": "ಹಣ", "chase": "ವಸೂಲಿ", "hold": "ತಡೆ", "and": "ಮತ್ತು",
        "cash_do": "{day}ದೊಳಗೆ {amount} ಹೊಂದಿಸಿ.",
        "chase_late": "ಇಂದೇ {party} ಗೆ ಕರೆ ಮಾಡಿ. {amount} ಬಾಕಿ ಇದೆ, ಸಾಮಾನ್ಯವಾಗಿ {days} ದಿನ ತಡ.",
        "chase_one": "ಇಂದೇ {party} ಗೆ ಕರೆ ಮಾಡಿ. {amount} ಬಾಕಿ ಇದೆ, {day}ದೊಳಗೆ ಬೇಕು.",
        "chase_early": "{day}ದೊಳಗೆ {amount} ಕೊಡಲು {party} ಅವರನ್ನು ಕೇಳಿ. ಬಿಲ್ ಬಾಕಿ ದಿನ {due}.",
        "chase_many": "ಇಂದೇ {parties} ಗೆ ಕರೆ ಮಾಡಿ. {day}ದೊಳಗೆ ಅವರಿಂದ {amount} ಬೇಕು.",
        "hold_pay": "{what} ಅನ್ನು {day} ಖರೀದಿಸಿ.", "hold_take": "{what} ಅನ್ನು {day} ತರಿಸಿ.", "goods": "{number} ಸರಕು",
        "slip": "ಆರ್ಡರ್ {order} {days} ದಿನ ತಡ.", "slip_one": "ಆರ್ಡರ್ {order} 1 ದಿನ ತಡ.", "no_slip": "ಯಾವ ಆರ್ಡರ್ ತಡವಾಗುವುದಿಲ್ಲ.",
        "stuck": "ಪರಿಶೀಲಿಸಿದ ದಿನಗಳಲ್ಲಿ ಆರ್ಡರ್ {order} ಹೋಗುವುದಿಲ್ಲ.",
        "end3": "ಇವುಗಳಲ್ಲಿ ಒಂದು ಸಾಕು.", "end2": "ಇವೆರಡರಲ್ಲಿ ಒಂದು ಸಾಕು.", "end1": "ಇದೊಂದೇ ಸಾಕು.",
        "end0": "Ripple ಪರಿಶೀಲಿಸಿದ ಯಾವ ಒಂದು ದಾರಿಯೂ ಸಾಕಾಗುವುದಿಲ್ಲ. ಇಂದೇ ನಿಮ್ಮ ಬ್ಯಾಂಕ್ ಮತ್ತು CA ಜೊತೆ ಮಾತನಾಡಿ.",
        "again": "ನಂತರ {day} ಮಿತಿ ಮತ್ತೆ ಮೀರುತ್ತದೆ.",
    },
    "hi": {
        "over_limit": "नमस्ते। {day} को आपका खाता बैंक लिमिट से {over} ऊपर जाएगा।",
        "over_limit_today": "नमस्ते। आज आपका खाता बैंक लिमिट से {over} ऊपर है।",
        "short": "नमस्ते। {day} को {over} कम पड़ेंगे।",
        "short_today": "नमस्ते। आज {over} कम हैं।",
        "clear": "नमस्ते। {until} तक आप बैंक लिमिट के अंदर हैं।",
        "clear_cash": "नमस्ते। {until} तक पैसा पूरा है।",
        "tightest": "सबसे तंग दिन {day} है, {room} बचेंगे।",
        "cash": "कैश", "chase": "वसूली", "hold": "रोकें", "and": "और",
        "cash_do": "{day} तक {amount} का इंतज़ाम करें।",
        "chase_late": "आज ही {party} को फ़ोन करें। {amount} बाकी हैं, अक्सर {days} दिन देर से देते हैं।",
        "chase_one": "आज ही {party} को फ़ोन करें। {amount} बाकी हैं, {day} तक चाहिए।",
        "chase_early": "{party} से {day} तक {amount} माँगें। बिल {due} को देय है।",
        "chase_many": "आज ही {parties} को फ़ोन करें। {day} तक उनसे {amount} चाहिए।",
        "hold_pay": "{what} {day} को खरीदें।", "hold_take": "{what} {day} को मँगाएँ।", "goods": "{number} का माल",
        "slip": "ऑर्डर {order} {days} दिन देर से जाएगा।", "slip_one": "ऑर्डर {order} 1 दिन देर से जाएगा।", "no_slip": "कोई ऑर्डर देर नहीं होगा।",
        "stuck": "जाँचे गए दिनों में ऑर्डर {order} नहीं जा पाएगा।",
        "end3": "इनमें से कोई एक काफ़ी है।", "end2": "इन दोनों में से कोई एक काफ़ी है।", "end1": "अकेला यही काफ़ी है।",
        "end0": "Ripple ने जो रास्ते जाँचे, उनमें से कोई अकेला काफ़ी नहीं है। आज ही अपने बैंक और CA से बात करें।",
        "again": "उसके बाद {day} को लिमिट फिर टूटेगी।",
    },
}


def long_day(value: str, lang: str) -> str:
    day = date.fromisoformat(value)
    name, month = DAYS[lang][day.weekday()], MONTHS[lang][day.month - 1]
    return f"{month} {day.day}, {name}" if lang == "kn" else f"{name} {day.day} {month}"


def compose(found: dict[str, Any], lang: str) -> dict[str, Any]:
    """The message as parts (for the screen) and as one text (for WhatsApp). Only answers that were proved enough are offered."""
    say = SAY[lang]
    bank = found["has_bank"]
    if found["state"] == "CLEAR":
        lead = say["clear" if bank else "clear_cash"].format(until=long_day(found["checked_until"], lang))
        end = say["tightest"].format(day=long_day(found["lowest"]["date"], lang), room=rupees(found["lowest"]["room_paise"]))
        return {"lead": lead, "ways": [], "end": end, "text": f"{lead}\n\n{end}"}
    over = found["over"]
    lead = say[("over_limit" if bank else "short") + ("_today" if over["day"] == 0 else "")].format(day=long_day(over["date"], lang), over=rupees(over["over_paise"]))
    ways = [{"kind": key, "name": say[key], "line": _line(found["answers"][key], say, lang)} for key in ("cash", "chase", "hold") if found["answers"][key]["enough"]]
    end = say[f"end{len(ways)}"]
    again = {a["later_break"]["date"] for a in found["answers"].values() if a["enough"] and a.get("later_break")}
    if again:
        end += " " + say["again"].format(day=long_day(min(again), lang))
    text = "\n\n".join([lead, *(f"*{w['name']}*: {w['line']}" for w in ways), end])
    return {"lead": lead, "ways": ways, "end": end, "text": text}


def _line(answer: dict[str, Any], say: dict[str, str], lang: str) -> str:
    if answer["kind"] == "CASH":
        return say["cash_do"].format(amount=rupees(answer["amount_paise"]), day=long_day(answer["by"], lang))
    if answer["kind"] == "CHASE":
        amount, by = rupees(answer["amount_paise"]), long_day(answer["by"], lang)
        parties = list(dict.fromkeys(b["party_name"] for b in answer["bills"]))
        if len(answer["bills"]) > 1:
            names = parties[0] if len(parties) == 1 else f"{', '.join(parties[:-1])} {say['and']} {parties[-1]}"
            return say["chase_many"].format(parties=names, amount=amount, day=by)
        bill = answer["bills"][0]
        if bill["not_due_yet"]:
            return say["chase_early"].format(party=bill["party_name"], amount=amount, day=by, due=long_day(bill["due_date"], lang))
        return say["chase_late" if (bill["days_late"] or 0) > 1 else "chase_one"].format(party=bill["party_name"], amount=amount, day=by, days=bill["days_late"])
    move = answer["purchase"]
    what = move["what"] or say["goods"].format(number=move["number"])
    if re.match(r"[A-Z][a-z]", what):
        what = what[0].lower() + what[1:]
    line = say["hold_pay" if move["moves"] == "PAYMENT" else "hold_take"].format(what=what, day=long_day(move["to"], lang))
    for order in move["orders"]:
        key = "stuck" if order["days"] is None else "slip_one" if order["days"] == 1 else "slip"
        line += " " + say[key].format(order=order["order_id"], days=order["days"])
    return line if move["orders"] else f"{line} {say['no_slip']}"


# ---------------------------------------------------------------- saving and the clock

def write(business_id: str) -> dict[str, Any]:
    """Run the forecast for today and save the message, replacing today's earlier one."""
    run = runs.baseline(business_id)
    found = answers.answers(run)
    texts = {lang: compose(found, lang) for lang in LANGUAGES}
    state = "CLEAR" if found["state"] == "CLEAR" else "NONE_ENOUGH" if found["none_enough"] else "OVER"
    version = query_one("SELECT data_version FROM business WHERE id = ?", (business_id,))["data_version"]
    day = today()
    with tx() as conn:
        conn.execute("DELETE FROM morning_message WHERE business_id = ? AND (date = ? OR date < ?)",
                     (business_id, day.isoformat(), (day - timedelta(days=KEEP_DAYS)).isoformat()))
        insert(conn, "morning_message", {"id": f"{business_id}-morning-{day.isoformat()}", "business_id": business_id, "date": day.isoformat(),
                                         "texts_json": json.dumps(texts, ensure_ascii=False), "state": state, "data_version": version, "ran_at": now_iso()})
    return saved(business_id)  # type: ignore[return-value]


def saved(business_id: str) -> dict[str, Any] | None:
    row = query_one("SELECT m.*, b.data_version AS version_now FROM morning_message m JOIN business b ON b.id = m.business_id WHERE m.business_id = ? AND m.date = ?",
                    (business_id, today().isoformat()))
    if row is None:
        return None
    texts = json.loads(row["texts_json"])
    for part in texts.values():
        part["whatsapp"] = f"https://wa.me/?text={quote(part['text'])}"  # opens WhatsApp with the text typed in; the person picks who and presses send
    return {"date": row["date"], "state": row["state"], "ran_at": row["ran_at"], "texts": texts, "out_of_date": row["data_version"] != row["version_now"]}


def clock() -> str:
    return datetime.now(IST).strftime("%H:%M")


def run_due(now: str | None = None) -> int:
    """Write today's message for every business whose time has come and that has none yet. A laptop that was off at the time catches up at start.
    Sandboxes are left out: they are throwaway copies, and their message is written when somebody opens it."""
    now = now or clock()
    rows = query("SELECT id FROM business WHERE morning_enabled = 1 AND is_sandbox = 0 AND morning_time <= ? "
                 "AND id NOT IN (SELECT business_id FROM morning_message WHERE date = ?) ORDER BY id", (now, today().isoformat()))
    done = 0
    for row in rows:
        try:
            write(row["id"])
            done += 1
        except Exception:  # noqa: BLE001 - one business with bad records must not stop the others
            log.exception("morning message failed for one business")
    return done


_stop = threading.Event()
_thread: threading.Thread | None = None


def _loop() -> None:
    while True:
        try:
            done = run_due()
            if done:
                log.info("morning message written for %s businesses", done)
        except Exception:  # noqa: BLE001 - the next check retries
            log.exception("morning check failed")
        if _stop.wait(CHECK_EVERY_S):
            return


def start() -> None:
    global _thread
    if _thread is not None:
        return
    _stop.clear()
    _thread = threading.Thread(target=_loop, name="morning-message", daemon=True)
    _thread.start()


def stop() -> None:
    global _thread
    _stop.set()
    if _thread is not None:
        _thread.join(timeout=2)
        _thread = None
