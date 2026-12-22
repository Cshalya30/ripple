"""The morning message: read today's, write it again, choose the time."""
from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from pydantic import Field

from ..core.auth import FINANCE, Principal, limiter, not_shared_demo
from ..core.db import now_iso, query_one, tx
from ..services import morning
from .app_routes import Strict

router = APIRouter()


class MorningBody(Strict):
    time: str = Field(min_length=5, max_length=5)
    enabled: bool = True


def payload(business_id: str) -> dict[str, Any]:
    row = query_one("SELECT morning_time, morning_enabled FROM business WHERE id = ?", (business_id,))
    return {"time": row["morning_time"], "enabled": bool(row["morning_enabled"]), "message": morning.saved(business_id)}


@router.get("/morning")
def get_morning(principal: Principal = Depends(FINANCE)):
    return payload(principal.business_id)


@router.post("/morning/run")
def run_morning(principal: Principal = Depends(FINANCE)):
    """Write today's message now, from the records as they stand."""
    limiter.check(f"morning:{principal.user_id}", 20, 60)
    morning.write(principal.business_id)
    return payload(principal.business_id)


@router.put("/morning")
def put_morning(body: MorningBody, principal: Principal = Depends(FINANCE)):
    not_shared_demo(principal)
    if not morning.TIME.fullmatch(body.time):
        raise HTTPException(status_code=422, detail={"code": "BAD_TIME"})
    with tx() as conn:
        conn.execute("UPDATE business SET morning_time = ?, morning_enabled = ?, updated_at = ? WHERE id = ?",
                     (body.time, int(body.enabled), now_iso(), principal.business_id))
    return payload(principal.business_id)
