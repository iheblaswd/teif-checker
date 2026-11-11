"""Plain-text rendering of a result."""

from __future__ import annotations

from .engine import Result

_LABEL = {
    "fr": {"error": "ERREUR", "warning": "AVERTISSEMENT", "info": "INFO",
           "ok": "Conforme : aucune erreur bloquante.", "ko": "Non conforme",
           "line": "ligne", "inferred": "contrôle déduit, non imposé par un texte"},
    "en": {"error": "ERROR", "warning": "WARNING", "info": "INFO",
           "ok": "Compliant: no blocking error.", "ko": "Not compliant",
           "line": "line", "inferred": "inferred check, not mandated by any text"},
}


def render_text(result: Result, lang: str = "fr") -> str:
    label = _LABEL.get(lang, _LABEL["fr"])
    lines = []
    if result.source:
        lines.append(result.source)
    if result.valid:
        lines.append(label["ok"])
    else:
        lines.append(f"{label['ko']} : {len(result.errors)} {label['error'].lower()}(s)")
    for f in result.findings:
        where = f" ({label['line']} {f.line})" if f.line else ""
        lines.append(f"  [{label[f.severity]}] {f.code}{where} {f.message}")
        if f.path:
            lines.append(f"      {f.path}")
        note = f"      source : {f.source}"
        if f.inferred:
            note += f" ({label['inferred']})"
        lines.append(note)
    return "\n".join(lines)
