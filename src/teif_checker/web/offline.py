"""Answers without a model: the catalogue explanation of a finding.

Used when no API key is configured and as the fallback when the model call
fails, so the page always answers something true.
"""

from __future__ import annotations

from typing import Any

_OFFLINE = {
    "fr": {"none": "Le moteur n'a relevé aucun problème sur cette facture.",
           "about": "À propos de « {message} »", "why": "Pourquoi c'est important : {why}",
           "fix": "Comment corriger : {fix}",
           "inferred": "Ce contrôle est déduit des définitions officielles : aucun texte ne l'impose.",
           "summary": "{errors} erreur(s) bloquante(s) et {warnings} point(s) à vérifier. "
                      "Sélectionnez un problème dans le rapport pour obtenir son explication.",
           "note": "Réponse automatique tirée du catalogue d'explications : l'agent IA n'est pas "
                   "configuré sur ce serveur, il ne peut donc pas répondre à une question libre."},
    "en": {"none": "The engine found no problem on this invoice.",
           "about": 'About "{message}"', "why": "Why it matters: {why}", "fix": "How to fix: {fix}",
           "inferred": "This check is inferred from the official definitions: no text mandates it.",
           "summary": "{errors} blocking error(s) and {warnings} point(s) to review. "
                      "Select a problem in the report to get its explanation.",
           "note": "Automatic reply from the explanation catalogue: the AI agent is not configured "
                   "on this server, so it cannot answer a free question."},
}


def offline_answer(report: dict[str, Any], selected: dict[str, Any] | None, lang: str = "fr") -> str:
    """Answer without a model: the catalogue explanation of the selected finding."""
    t = _OFFLINE.get(lang, _OFFLINE["fr"])
    findings = report.get("findings") or []
    target = selected or next((f for f in findings if f.get("severity") == "error"), None)
    if not findings:
        body = t["none"]
    elif target is None or not selected and len(findings) > 1:
        body = t["summary"].format(errors=report.get("errors", 0), warnings=report.get("warnings", 0))
    else:
        lines = [t["about"].format(message=target.get("message", ""))]
        if target.get("why"):
            lines.append(t["why"].format(why=target["why"]))
        if target.get("fix"):
            lines.append(t["fix"].format(fix=target["fix"]))
        if target.get("inferred"):
            lines.append(t["inferred"])
        body = "\n\n".join(lines)
    return body + "\n\n" + t["note"]
