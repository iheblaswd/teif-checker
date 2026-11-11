"""GET /api/sample: a demo invoice with typical defects."""

from __future__ import annotations

from fastapi import APIRouter
from fastapi.responses import PlainTextResponse

from ..sample import sample_invoice

router = APIRouter()


@router.get("/api/sample", response_class=PlainTextResponse)
def sample() -> str:
    return sample_invoice()
