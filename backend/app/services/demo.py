"""The shared demo business: seeding and self-heal.

The credentialed demo business (`SHARED_DEMO_BUSINESS`) is shared by everyone who may sign in to its three accounts, so it
is restored to the seeded state whenever its records have changed. A change is detected by `data_version`, which every
write to records bumps: the version recorded right after the last seed is `business.seeded_data_version`.

`SHARED_DEMO_RESEED_HOURS` (default 24, 0 = off) is how often the running process checks, and the check also runs at
startup. Sandbox copies ("Open demo business") are private and are not touched here.
"""
from __future__ import annotations

import logging
import os
import threading

from ..core.auth import SHARED_DEMO_BUSINESS
from ..core.db import delete_business_data, query_one, today, tx
from ..records import seed as demo_seed
from ..records.seed import seed_business
from . import runs

log = logging.getLogger("ripple")

_stop = threading.Event()
_thread: threading.Thread | None = None


def reseed_hours() -> float:
    try:
        return max(0.0, float(os.getenv("SHARED_DEMO_RESEED_HOURS", "24")))
    except ValueError:
        return 24.0


def seed_shared_demo() -> None:
    """Replace the shared demo's records with the seeded state. `data_version` only ever goes up, so cached runs never collide."""
    business_id = SHARED_DEMO_BUSINESS
    row = query_one("SELECT data_version FROM business WHERE id = ?", (business_id,))
    version = (row["data_version"] + 1) if row else 0
    with tx() as conn:
        if row:
            delete_business_data(conn, business_id)
            conn.execute("DELETE FROM business WHERE id = ?", (business_id,))
        seed_business(conn, business_id, today())
        conn.execute("UPDATE business SET data_version = ?, seeded_data_version = ? WHERE id = ?", (version, version, business_id))
    runs.invalidate(business_id)


def reseed_if_modified() -> bool:
    """Seed the shared demo if it is missing or its records changed since the last seed. Returns whether it did."""
    row = query_one("SELECT name, data_version, seeded_data_version FROM business WHERE id = ?", (SHARED_DEMO_BUSINESS,))
    if (row is not None and row["seeded_data_version"] is not None and row["data_version"] == row["seeded_data_version"]
            and row["name"] == demo_seed.business_name()):
        return False
    seed_shared_demo()
    return True


def ensure_seeded() -> bool:
    """Startup: always seed a missing demo; restore a modified one unless self-heal is off."""
    if query_one("SELECT id FROM business WHERE id = ?", (SHARED_DEMO_BUSINESS,)) is None:
        seed_shared_demo()
        return True
    if reseed_hours() > 0:
        return reseed_if_modified()
    # Self-heal off: still switch datasets when DEMO_SEED changed since the last seed.
    row = query_one("SELECT name FROM business WHERE id = ?", (SHARED_DEMO_BUSINESS,))
    if row is not None and row["name"] != demo_seed.business_name():
        seed_shared_demo()
        return True
    return False


def _loop(interval_s: float) -> None:
    while not _stop.wait(interval_s):
        try:
            if reseed_if_modified():
                log.info("shared demo was modified; restored to the seeded state")
        except Exception:  # noqa: BLE001 - a failed check must not kill the thread; the next interval retries
            log.exception("shared demo self-heal failed")


def start_reseeder() -> None:
    """Background self-heal, started from main.py's lifespan. Does nothing when SHARED_DEMO_RESEED_HOURS is 0."""
    global _thread
    hours = reseed_hours()
    if hours <= 0 or _thread is not None:
        return
    _stop.clear()
    _thread = threading.Thread(target=_loop, args=(hours * 3600,), name="shared-demo-reseed", daemon=True)
    _thread.start()


def stop_reseeder() -> None:
    global _thread
    _stop.set()
    if _thread is not None:
        _thread.join(timeout=2)
        _thread = None
