"""GET /api/invoices/{id}: one invoice with its report and its journey."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException

from .. import store, summary
from ..importing import verdict
from ..reporting import language

router = APIRouter()


@router.get("/api/invoices/{invoice_id}")
def invoice_detail(invoice_id: int, lang: str = "fr") -> dict[str, Any]:
    """The report is computed again on every read, so a stored invoice always
    gets the current rules; the stored verdict is refreshed if it changed."""
    found = store.get(invoice_id)
    if found is None:
        raise HTTPException(404, "invoice not found")
    invoice, xml = found
    report, fields = verdict(xml, language(lang))
    if any(invoice[key] != fields[key] for key in fields):
        store.update(invoice_id, fields)
        invoice.update(fields)
    return {"invoice": invoice, "journey": summary.journey(invoice), "report": report}
