"""Fail if a textile word from the old demo appears outside the places allowed to keep it (PROMPT 04).

    python scripts/check_demo_words.py

The legacy_textile seed, the legacy frontend copy and the tests that pin DEMO_SEED=legacy_textile keep the old demo
for rollback until 5 Feb. Everything else (the carton seed, rebrand screens, i18n, docs, README, fixtures) must be clean.
"""
from __future__ import annotations

import re
import subprocess
import sys

WORDS = re.compile(r"\b(yarns?|silks?|zari|sarees?|boutiques?|fabrics?|dyes?|dyeing|cotton|garments?|mahalakshmi|kaveri)\b", re.I)

# Whole paths (prefixes) allowed to name the old demo.
ALLOWED_PATHS = (
    "backend/app/records/seed_legacy_textile.py",  # the legacy demo itself
    "frontend/src/legacy/",  # wording shown only by VITE_BRAND=legacy builds
    "tests/",  # the backend suite pins DEMO_SEED=legacy_textile (tests/support.py)
    "e2e/smoke.mjs",  # journeys against the default (legacy) demo; they switch with the default at PROMPT 10
    "e2e/regression-journeys.mjs",
    "rebrand-kit/",  # the rebrand plan describes what is being replaced
    "scripts/check_demo_words.py",
)
# Single lines allowed elsewhere: (path, exact text the line contains).
ALLOWED_LINES = (
    (".gitignore", "yarn-"),  # the Yarn package manager's logs
    ("backend/app/core/auth.py", 'SHARED_DEMO_BUSINESS = "mahalakshmi"'),  # internal id; renaming orphans demo accounts
)
SKIP_SUFFIXES = (".png", ".jpg", ".jpeg", ".webp", ".avif", ".ico", ".woff", ".woff2", ".ttf", ".pdf", ".db", ".lock")


def main() -> int:
    files = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard"], check=True,
                           capture_output=True, text=True).stdout.splitlines()
    hits = []
    for path in files:
        if path.startswith(ALLOWED_PATHS) or path.endswith(SKIP_SUFFIXES) or path.endswith("package-lock.json"):
            continue
        try:
            text = open(path, encoding="utf-8").read()
        except (UnicodeDecodeError, FileNotFoundError, IsADirectoryError):
            continue
        for number, line in enumerate(text.splitlines(), 1):
            if WORDS.search(line) and not any(path == p and snippet in line for p, snippet in ALLOWED_LINES):
                hits.append(f"{path}:{number}: {line.strip()[:160]}")
    if hits:
        print("Textile words from the old demo outside the allowed places:")
        print("\n".join(hits))
        return 1
    print("demo words: clean (old demo only in the legacy seed, legacy frontend copy and legacy tests)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
