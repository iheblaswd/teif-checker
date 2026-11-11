"""POST /api/check: check an invoice."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException, Request

from ..reporting import MAX_BYTES, language, report_for

router = APIRouter()


@router.post("/api/check")
async def check_invoice(request: Request, lang: str = "fr") -> dict[str, Any]:
    """Check the TEIF XML sent as the raw request body."""
    declared = request.headers.get("content-length")
    if declared and declared.isdigit() and int(declared) > MAX_BYTES:
        raise HTTPException(413, "file too large")
    data = await request.body()
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "file too large")
    return report_for(data, language(lang))
