"""Business-language explanations: why a finding matters and how to fix it.

The engine's messages say *what* is wrong, in the specification's terms. This
layer says why an accountant or a business owner should care, and what to do,
without XML vocabulary.
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from .engine import Result
from .model import Finding

_TITLES = {
    "fr": {"error": "Bloquant : TTN rejettera la facture", "warning": "À vérifier", "info": "Pour information",
           "why": "Pourquoi c'est important", "fix": "Comment corriger", "where": "Où", "line": "ligne",
           "ok": "Aucune erreur bloquante.", "ko": "erreur(s) bloquante(s)", "warn": "point(s) à vérifier",
           "inferred": "Contrôle de cohérence déduit des définitions officielles : aucun texte ne l'impose.",
           "times": "fois"},
    "en": {"error": "Blocking: TTN will reject the invoice", "warning": "To review", "info": "For information",
           "why": "Why it matters", "fix": "How to fix", "where": "Where", "line": "line",
           "ok": "No blocking error.", "ko": "blocking error(s)", "warn": "point(s) to review",
           "inferred": "Coherence check inferred from the official definitions: no text mandates it.",
           "times": "times"},
}


@lru_cache(maxsize=1)
def catalogue() -> dict[str, dict[str, dict[str, str]]]:
    path = Path(__file__).parent / "data" / "explanations.json"
    return json.loads(path.read_text(encoding="utf-8"))


def explain(finding: Finding, lang: str = "fr") -> dict[str, str]:
    """Return ``{"why": ..., "fix": ...}`` for a finding ('' when unknown)."""
    entry = catalogue().get(finding.code, {})
    return entry.get(lang) or entry.get("fr") or {"why": "", "fix": ""}


def render_markdown(result: Result, lang: str = "fr") -> str:
    """A report a non-technical reader can act on, grouped by severity."""
    t = _TITLES.get(lang, _TITLES["fr"])
    out: list[str] = []
    name = Path(result.source).name if result.source else ""
    out.append(f"## {name}" if name else "## TEIF")
    if result.valid and not result.warnings:
        out.append(f"**{t['ok']}**")
    else:
        out.append(f"**{len(result.errors)} {t['ko']}, {len(result.warnings)} {t['warn']}.**")
    for severity in ("error", "warning", "info"):
        group = [f for f in result.findings if f.severity == severity]
        if not group:
            continue
        out.append(f"\n### {t[severity]}")
        seen: dict[tuple[str, str], list[Finding]] = {}
        for finding in group:  # same problem on several lines is shown once
            seen.setdefault((finding.code, finding.message), []).append(finding)
        for (code, message), same in seen.items():
            detail = explain(same[0], lang)
            count = f" ({len(same)} {t['times']})" if len(same) > 1 else ""
            out.append(f"\n**{message}**{count}  \n`{code}`")
            lines = ", ".join(str(f.line) for f in same if f.line)
            if lines:
                out.append(f"- {t['where']} : {t['line']} {lines}")
            if detail.get("why"):
                out.append(f"- {t['why']} : {detail['why']}")
            if detail.get("fix"):
                out.append(f"- {t['fix']} : {detail['fix']}")
            if same[0].inferred:
                out.append(f"- {t['inferred']}")
    return "\n".join(out)
