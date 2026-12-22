"""Uploads waiting for the owner to look at them. Kept in memory, but never without a limit: the oldest go first and all expire."""
from __future__ import annotations

import threading
import time
import uuid
from typing import Any


class DraftBox:
    def __init__(self, *, most: int = 200, per_business: int = 6, ttl_s: int = 3600) -> None:
        self.most, self.per_business, self.ttl_s = most, per_business, ttl_s
        self._items: dict[str, tuple[float, str, Any]] = {}
        self._lock = threading.Lock()

    def put(self, business_id: str, value: Any) -> str:
        draft_id = uuid.uuid4().hex
        with self._lock:
            self._sweep()
            own = [k for k, (_, owner, _v) in self._items.items() if owner == business_id]
            for key in own[: max(0, len(own) - self.per_business + 1)] or []:
                del self._items[key]
            while len(self._items) >= self.most:
                del self._items[next(iter(self._items))]
            self._items[draft_id] = (time.monotonic(), business_id, value)
        return draft_id

    def get(self, business_id: str, draft_id: str) -> Any | None:
        with self._lock:
            self._sweep()
            item = self._items.get(draft_id)
        return item[2] if item and item[1] == business_id else None

    def drop(self, draft_id: str) -> None:
        with self._lock:
            self._items.pop(draft_id, None)

    def _sweep(self) -> None:
        old = time.monotonic() - self.ttl_s
        for key in [k for k, (at, _, _v) in self._items.items() if at < old]:
            del self._items[key]

    def __len__(self) -> int:
        return len(self._items)
