"""Upload a Tally export, look at what Ripple read, then save it."""
from __future__ import annotations

from typing import Any, Literal
from urllib.parse import unquote

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from pydantic import Field
from starlette.concurrency import run_in_threadpool

from ..core.auth import FINANCE, Principal, limiter, not_shared_demo
from ..core.db import today
from ..records.tally import TallyError, TallyFile, parse_tally
from ..records.tally_samples import FILES, MEDIA, sample_file
from ..services import tally_import
from ..services.drafts import DraftBox
from .app_routes import Strict, after_write, run_meta

router = APIRouter()
_drafts = DraftBox()


class ApplyBody(Strict):
    draft_ids: list[str] = Field(min_length=1, max_length=3)
    close_missing: bool = True
    overdue_days: int = Field(strict=True, default=60, ge=0, le=365)


@router.post("/tally/preview")
async def tally_preview(request: Request, report: Literal["RECEIVABLE", "PAYABLE", "STOCK"], fix: str = Query("", max_length=200, pattern=r"^(\d{1,2}:[a-z]*(,|$))*$"), principal: Principal = Depends(FINANCE)):
    """Reads the file and saves nothing. `fix` is the owner's own match for a column, "3:party,5:" where nothing after the colon leaves it out."""
    limiter.check(f"tally:{principal.user_id}", 30, 60)
    data = await request.body()
    filename = unquote(request.headers.get("x-filename", ""))[:160]

    def read() -> dict[str, Any]:
        file = parse_tally(report, data, {int(k): v for k, _, v in (part.partition(":") for part in fix.split(",") if part)})
        return {"draft_id": _drafts.put(principal.business_id, file), "filename": filename, **tally_import.preview(principal.business_id, file)}

    try:
        return await run_in_threadpool(read)
    except TallyError as exc:
        raise HTTPException(status_code=422, detail={"code": exc.code, **exc.details}) from exc


@router.post("/tally/apply")
def tally_apply(body: ApplyBody, principal: Principal = Depends(FINANCE)):
    not_shared_demo(principal)
    files: list[TallyFile] = []
    for draft_id in dict.fromkeys(body.draft_ids):
        file = _drafts.get(principal.business_id, draft_id)
        if file is None:
            raise HTTPException(status_code=404, detail={"code": "UNKNOWN_DRAFT"})
        if any(f.report == file.report for f in files):
            raise HTTPException(status_code=422, detail={"code": "TALLY_SAME_REPORT_TWICE"})
        files.append(file)
    done = tally_import.apply(principal.business_id, principal.user_id, files, close_missing=body.close_missing, overdue_days=body.overdue_days)
    for draft_id in body.draft_ids:
        _drafts.drop(draft_id)
    return {"saved": done, "run": run_meta(after_write(principal.business_id))}


@router.get("/tally/samples/{filename}")
def tally_sample(filename: str, principal: Principal = Depends(FINANCE)):
    del principal
    if filename not in FILES:
        raise HTTPException(status_code=404, detail={"code": "NOT_FOUND"})
    return Response(sample_file(filename, today()), media_type=MEDIA[filename.rsplit(".", 1)[1]],
                    headers={"Content-Disposition": f'attachment; filename="sample-{filename}"'})
