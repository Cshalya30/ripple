"""The bank account and everything that hangs off it: the limit, the three answers, the stock statement."""
from __future__ import annotations

from typing import Any, Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import Field, field_validator

from ..core.auth import FINANCE, Principal, not_shared_demo
from ..services import answers, bank, runs
from ..simulation.schemas import MAX_SAFE_INTEGER
from .app_routes import Paise, Strict, after_write, current_run, run_meta

router = APIRouter()

Bps = Field(strict=True, ge=0, le=10_000)


class BankBody(Strict):
    label: str = Field(min_length=1, max_length=80)
    kind: Literal["CC", "OD"] = "CC"
    sanctioned_limit_paise: int = Paise
    annual_rate_bps: int = Bps
    use_drawing_power: bool = True
    stock_margin_bps: int = Field(strict=True, default=bank.DEFAULTS["stock_margin_bps"], ge=0, le=10_000)
    debtor_margin_bps: int = Field(strict=True, default=bank.DEFAULTS["debtor_margin_bps"], ge=0, le=10_000)
    debtor_age_days: int = Field(strict=True, default=bank.DEFAULTS["debtor_age_days"], ge=1, le=365)
    statement_max_age_months: int = Field(strict=True, default=bank.DEFAULTS["statement_max_age_months"], ge=1, le=12)
    used_today_paise: int | None = Field(strict=True, default=None, ge=0, le=MAX_SAFE_INTEGER // 1000)

    @field_validator("label")
    @classmethod
    def _label(cls, value: str) -> str:
        value = " ".join(value.split())
        if not value:
            raise ValueError("Give the account a name.")
        return value


def bank_payload(principal: Principal) -> dict[str, Any]:
    run = current_run(principal)
    return {"account": bank.status(principal.business_id), "forecast": run.derived["summary"].get("bank"),
            "days": run.derived["series"] if run.built.snapshot.bank_limit else [],
            "days_on_time": runs.on_time_series(run) if run.built.snapshot.bank_limit else None, "defaults": bank.DEFAULTS, "run": run_meta(run)}


@router.get("/bank")
def get_bank(principal: Principal = Depends(FINANCE)):
    return bank_payload(principal)


@router.get("/answers")
def get_answers(principal: Principal = Depends(FINANCE)):
    """The day the money runs out, by how much, and the three ways out. Each one is marked enough only from its own engine run."""
    run = current_run(principal)
    return answers.answers(run) | {"run": run_meta(run)}


@router.put("/bank")
def put_bank(body: BankBody, principal: Principal = Depends(FINANCE)):
    not_shared_demo(principal)
    changes = body.model_dump(exclude={"used_today_paise"})
    bank.save_account(principal.business_id, changes, body.used_today_paise)
    after_write(principal.business_id)
    return bank_payload(principal)


@router.delete("/bank")
def delete_bank(principal: Principal = Depends(FINANCE)):
    not_shared_demo(principal)
    if not bank.remove_account(principal.business_id):
        raise HTTPException(status_code=404, detail={"code": "NOT_FOUND"})
    after_write(principal.business_id)
    return bank_payload(principal)
