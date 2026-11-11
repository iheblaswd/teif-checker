"""POST /api/invoices/zip: add every invoice of an archive."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException, Request

from ..archive import MAX_ARCHIVE_BYTES, ArchiveError, read_invoices
from ..importing import import_invoice
from ..reporting import language

router = APIRouter()


@router.post("/api/invoices/zip", status_code=201)
async def add_archive(request: Request, lang: str = "fr") -> dict[str, Any]:
    data = await request.body()
    if len(data) > MAX_ARCHIVE_BYTES:
        raise HTTPException(413, "archive too large")
    try:
        invoices, skipped = read_invoices(data)
    except ArchiveError as exc:
        raise HTTPException(422, str(exc)) from exc
    imported = [import_invoice(name, content, language(lang)) for name, content in invoices]
    return {"imported": imported, "skipped": skipped}
