"""GET /api/invoices: the workspace list."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter

from .. import store

router = APIRouter()


@router.get("/api/invoices")
def list_invoices(status: str | None = None) -> dict[str, Any]:
    """Invoices, newest first, optionally filtered by verdict, with the counts
    per verdict for the filter buttons."""
    return {"invoices": store.list_all(status), "counts": store.counts()}
