"""POST /api/ask: a question about a report."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from .. import agent
from ..reporting import language

router = APIRouter()


class Turn(BaseModel):
    role: str
    content: str = Field(max_length=4000)


class Question(BaseModel):
    question: str = Field(min_length=1, max_length=agent.MAX_QUESTION)
    report: dict[str, Any]
    selected: int | None = None
    history: list[Turn] = Field(default_factory=list, max_length=20)
    lang: str = "fr"


@router.post("/api/ask")
def ask(body: Question) -> dict[str, str]:
    """Answer a question about a report previously returned by /api/check.

    The server keeps no session: the page sends the report back with each
    question.
    """
    findings = body.report.get("findings")
    if not isinstance(findings, list) or len(findings) > 500:
        raise HTTPException(422, "report.findings must be a list")
    selected = None
    if body.selected is not None:
        selected = next((f for f in findings if isinstance(f, dict) and f.get("id") == body.selected), None)
    return agent.answer(body.question, body.report, selected,
                        [turn.model_dump() for turn in body.history], language(body.lang))
