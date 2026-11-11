"""POST /api/invoices: add one invoice to the workspace."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException, Request

from ..importing import import_invoice
from ..reporting import MAX_BYTES, language

router = APIRouter()


@router.post("/api/invoices", status_code=201)
async def add_invoice(request: Request, name: str = "facture.xml", lang: str = "fr") -> dict[str, Any]:
    """Store the TEIF XML sent as the request body and return its summary.

    Anything is accepted, including a file that is not TEIF: it is stored as a
    rejected invoice so the user sees why, instead of an upload error.
    """
    data = await request.body()
    if not data.strip():
        raise HTTPException(422, "empty file")
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "file too large")
    return {"invoice": import_invoice(name, data, language(lang))}
