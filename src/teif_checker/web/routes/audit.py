"""GET /api/audit: the workspace audit."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter

from ..reporting import language
from ..workspace_audit import audit

router = APIRouter()


@router.get("/api/audit")
def workspace_audit(lang: str = "fr") -> dict[str, Any]:
    return audit(language(lang))
