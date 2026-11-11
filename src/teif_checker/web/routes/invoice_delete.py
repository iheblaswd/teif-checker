"""DELETE /api/invoices: remove invoices from the workspace."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from .. import store

router = APIRouter()


@router.delete("/api/invoices/{invoice_id}")
def delete_invoice(invoice_id: int) -> dict[str, int]:
    if not store.delete(invoice_id):
        raise HTTPException(404, "invoice not found")
    return {"deleted": 1}


@router.delete("/api/invoices")
def clear_workspace(confirm: str = "") -> dict[str, int]:
    """Empty the workspace. Requires ``?confirm=all`` so it cannot happen by accident."""
    if confirm != "all":
        raise HTTPException(400, "pass confirm=all to delete every invoice")
    return {"deleted": store.clear()}
