"""Which demo dataset to seed: `DEMO_SEED` picks it.

- `legacy_textile` (the default until PROMPT 10): the pre-rebrand demo, kept unchanged for rollback.
- `carton`: Tunga Box & Board, a corrugated box unit in Peenya.

Both modules expose the same `seed_business(conn, business_id, anchor, *, is_sandbox=False)`. The demo account names
follow the dataset, so the person signed in matches the owner on the business record.
"""
from __future__ import annotations

import os
import sqlite3
from datetime import date
from types import ModuleType

from . import seed_carton, seed_legacy_textile

DEFAULT_SEED = "legacy_textile"
SEEDS: dict[str, ModuleType] = {"legacy_textile": seed_legacy_textile, "carton": seed_carton}

# The business name each dataset seeds; a stored demo with another name was seeded from another dataset.
NAMES: dict[str, str] = {"legacy_textile": seed_legacy_textile.NAME, "carton": seed_carton.NAME}

# Names of the three demo accounts, by role, for each dataset.
PEOPLE: dict[str, dict[str, str]] = {
    "legacy_textile": {"OWNER": "Meera Sundaram", "ACCOUNTANT": "Ravi Kumar", "SUPERVISOR": "Selvi Murugan"},
    "carton": seed_carton.PEOPLE,
}


def current() -> str:
    name = (os.getenv("DEMO_SEED") or DEFAULT_SEED).strip()
    if name not in SEEDS:
        raise RuntimeError(f"DEMO_SEED={name!r} is not a demo dataset; use one of: {', '.join(SEEDS)}")
    return name


def business_name() -> str:
    return NAMES[current()]


def people() -> dict[str, str]:
    return PEOPLE[current()]


def seed_business(conn: sqlite3.Connection, business_id: str, anchor: date, *, is_sandbox: bool = False) -> None:
    SEEDS[current()].seed_business(conn, business_id, anchor, is_sandbox=is_sandbox)
