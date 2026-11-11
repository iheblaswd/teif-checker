"""Turns raw invoice bytes into the report the page and the agent share."""

from __future__ import annotations

from typing import Any

from ..engine import check
from ..explain import explain

MAX_BYTES = 2 * 1024 * 1024  # a TEIF invoice is a few kilobytes; 2 MB is generous
EXCERPT_CONTEXT = 2


def language(value: str | None) -> str:
    return value if value in ("fr", "en") else "fr"


def _excerpt(lines: list[str], line: int | None) -> str:
    """A few source lines around a finding, so the agent can quote the value."""
    if not line or line < 1 or line > len(lines):
        return ""
    start, end = max(0, line - 1 - EXCERPT_CONTEXT), min(len(lines), line + EXCERPT_CONTEXT)
    return "\n".join(f"{n + 1}: {lines[n][:200]}" for n in range(start, end))


def report_for(data: bytes, lang: str = "fr") -> dict[str, Any]:
    """Run the engine and attach to each finding its explanation and excerpt."""
    result = check(data, lang=lang)
    lines = data.decode("utf-8", errors="replace").splitlines()
    report = result.to_dict()
    for index, (finding, raw) in enumerate(zip(report["findings"], result.findings)):
        detail = explain(raw, lang)
        finding.update(id=index, why=detail.get("why", ""), fix=detail.get("fix", ""),
                       excerpt=_excerpt(lines, raw.line))
    return report
