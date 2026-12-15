"""Load the repo's `.env` once, at startup, so every module sees the same settings.

Real environment variables always win (`override=False`), so a platform's variables beat a stray file. The file is optional.
`RIPPLE_ENV_FILE` points at another file, or is set empty to load none (the tests do this so a developer's own `.env` cannot leak in).
"""
from __future__ import annotations

import os
from pathlib import Path

DEFAULT_ENV_FILE = Path(__file__).resolve().parents[3] / ".env"


def load_env_file(path: str | os.PathLike[str] | None = None) -> bool:
    """Read KEY=VALUE pairs from the env file into os.environ without replacing anything already set. Returns whether a file was read."""
    if path is None:
        configured = os.environ.get("RIPPLE_ENV_FILE")
        path = DEFAULT_ENV_FILE if configured is None else configured
    if not str(path):
        return False
    file = Path(path)
    if not file.is_file():
        return False
    from dotenv import load_dotenv
    return bool(load_dotenv(file, override=False))
