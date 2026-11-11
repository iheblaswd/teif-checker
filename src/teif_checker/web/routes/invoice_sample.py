"""POST /api/invoices/sample: add the demo invoices to the workspace."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter

from ..importing import import_invoice
from ..reporting import language
from ..sample import SAMPLE_SET, sample_set

router = APIRouter()


@router.post("/api/invoices/sample", status_code=201)
def add_samples(lang: str = "fr") -> dict[str, Any]:
    """Fictitious invoices covering the three verdicts, to try the workspace."""
    return {"imported": [import_invoice(name, xml.encode("utf-8"), language(lang)) for name, xml in sample_set()],
            "count": len(SAMPLE_SET)}
