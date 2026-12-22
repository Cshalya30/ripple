"""The CA's desk: the client list, the monthly stock statement, its files, and who may open whose books.

A CA has no business of their own here. Every route that takes a client checks `ca_access` first; an owner or accountant always gets their own
business, whatever the request says.
"""
from __future__ import annotations

import secrets
from typing import Any, Literal

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from pydantic import Field, field_validator

from ..core.auth import OWNER, Principal, limiter, not_shared_demo, require
from ..core.db import insert, query, query_one, tx
from ..services import bank, statement_files, statements
from ..simulation.schemas import MAX_SAFE_INTEGER
from .app_routes import Strict, after_write

router = APIRouter()
CA = require("CA")
BOOKS = require("OWNER", "ACCOUNTANT", "CA")

Rupees = Field(strict=True, default=None, ge=0, le=MAX_SAFE_INTEGER // 1000)
Bps = Field(strict=True, default=None, ge=0, le=10_000)


def client_of(principal: Principal = Depends(BOOKS), client: str | None = Query(default=None, max_length=120)) -> str:
    """The business this request is about. A CA must name one that has let them in; an unknown one and a closed one get the same answer."""
    if principal.role != "CA":
        if client is not None and client != principal.business_id:
            raise HTTPException(status_code=404, detail={"code": "NO_CLIENT"})
        return principal.business_id
    if not client or not statements.may_open(principal.user_id, client):
        raise HTTPException(status_code=404, detail={"code": "NO_CLIENT"})
    return client


def guarded(work, *args: Any) -> Any:
    try:
        return work(*args)
    except statements.StatementError as error:
        raise HTTPException(status_code={"NO_STATEMENT": 404, "STATEMENT_FINAL": 409}.get(error.code, 422), detail={"code": error.code}) from error


@router.get("/ca/clients")
def get_clients(principal: Principal = Depends(CA)):
    return {"clients": statements.clients(principal.user_id)}


# ---------------------------------------------------------------- statements

class StartBody(Strict):
    period: str = Field(min_length=7, max_length=7)


class StatementBody(Strict):
    stock_paise: int | None = Rupees
    unpaid_suppliers_paise: int | None = Rupees
    debtors_paise: int | None = Rupees
    debtors_old_paise: int | None = Rupees
    stock_margin_bps: int | None = Bps
    debtor_margin_bps: int | None = Bps
    debtor_age_days: int | None = Field(strict=True, default=None, ge=1, le=365)
    note: str | None = Field(default=None, max_length=1000)

    @field_validator("note")
    @classmethod
    def _note(cls, value: str | None) -> str | None:
        return None if value is None else "".join(c for c in value if c == "\n" or c.isprintable()).strip()


@router.get("/statements")
def get_statements(client: str = Depends(client_of)):
    business = query_one("SELECT name, is_sample FROM business WHERE id = ?", (client,))
    return {"business": {"name": business["name"], "is_sample": bool(business["is_sample"])}, **statements.listing(client)}


@router.post("/statements")
def start_statement(body: StartBody, client: str = Depends(client_of), principal: Principal = Depends(BOOKS)):
    not_shared_demo(principal)
    return guarded(statements.start, client, body.period)


@router.get("/statements/{period}")
def get_statement(period: str, client: str = Depends(client_of)):
    return guarded(statements.view, client, period)


@router.put("/statements/{period}")
def put_statement(period: str, body: StatementBody, client: str = Depends(client_of), principal: Principal = Depends(BOOKS)):
    not_shared_demo(principal)
    return guarded(statements.change, client, period, body.model_dump(exclude_none=True))


@router.post("/statements/{period}/{step}")
def move_statement(period: str, step: Literal["reread", "final", "reopen"], client: str = Depends(client_of), principal: Principal = Depends(BOOKS)):
    not_shared_demo(principal)
    if step == "reread":
        return guarded(statements.reread, client, period)
    guarded(statements.finish, client, period, step == "final")
    after_write(client)
    return guarded(statements.view, client, period)


@router.get("/statements/{period}/file.{kind}")
def statement_file(period: str, kind: Literal["xlsx", "pdf"], client: str = Depends(client_of), principal: Principal = Depends(BOOKS)):
    limiter.check(f"statement-file:{principal.user_id}", 30, 60)
    s = guarded(statements.view, client, period)
    make = statement_files.excel if kind == "xlsx" else statement_files.pdf
    media = "application/pdf" if kind == "pdf" else "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    return Response(make(s, bank.status(client)), media_type=media, headers={
        "Content-Disposition": f'attachment; filename="stock-statement-{s["period"]}-draft.{kind}"', "Cache-Control": "no-store", "X-Content-Type-Options": "nosniff"})


# ---------------------------------------------------------------- who may open the books

class ShareBody(Strict):
    email: str = Field(min_length=3, max_length=200)


def access(business_id: str) -> dict[str, Any]:
    return {"cas": query("SELECT u.id, u.name, u.email FROM ca_access a JOIN user u ON u.id = a.user_id WHERE a.business_id = ? ORDER BY u.name, u.id", (business_id,))}


@router.get("/ca/access")
def get_access(principal: Principal = Depends(OWNER)):
    return access(principal.business_id)


@router.post("/ca/access")
def give_access(body: ShareBody, request: Request, principal: Principal = Depends(OWNER)):
    """Let a CA who already has a Ripple CA account open this business's statements."""
    not_shared_demo(principal)
    limiter.check(f"ca-access:{principal.user_id}", 10, 3600)
    ca = query_one("SELECT id FROM user WHERE email = ? AND role = 'CA'", (body.email.strip().lower(),))
    if ca is None:
        raise HTTPException(status_code=404, detail={"code": "NO_CA_ACCOUNT"})
    if not statements.may_open(ca["id"], principal.business_id):
        with tx() as conn:
            insert(conn, "ca_access", {"id": f"ca-{secrets.token_hex(8)}", "user_id": ca["id"], "business_id": principal.business_id})
    return access(principal.business_id)


@router.delete("/ca/access/{user_id}")
def take_access(user_id: str, principal: Principal = Depends(OWNER)):
    not_shared_demo(principal)
    with tx() as conn:
        count = conn.execute("DELETE FROM ca_access WHERE user_id = ? AND business_id = ?", (user_id, principal.business_id)).rowcount
    if not count:
        raise HTTPException(status_code=404, detail={"code": "NOT_FOUND"})
    return access(principal.business_id)
