"""GET /api/clients: customers of the workspace."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter

from ..clients import clients
from ..reporting import language

router = APIRouter()


@router.get("/api/clients")
def workspace_clients(lang: str = "fr") -> dict[str, Any]:
    return clients(language(lang))
