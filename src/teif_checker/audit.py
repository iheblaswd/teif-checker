"""Audit a batch of invoices: one verdict per file, and what to fix first.

A one-off error is a typo. The same code on forty files is a setting in the
invoicing software: fixing it once fixes them all. The audit ranks problems by
how many files they touch for that reason.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

from .engine import Result, check
from .explain import explain

_T = {
    "fr": {"title": "Audit des factures TEIF", "files": "Fichiers contrôlés", "ok": "Conformes",
           "ko": "Non conformes (TTN les rejettera)", "warn": "Conformes avec points à vérifier",
           "first": "À corriger en priorité", "problem": "Problème", "count": "Fichiers", "fix": "Correction",
           "per_file": "Détail par fichier", "file": "Fichier", "verdict": "Verdict", "codes": "Codes",
           "v_ok": "conforme", "v_ko": "rejeté", "v_warn": "à vérifier", "none": "Aucun problème détecté."},
    "en": {"title": "TEIF invoice audit", "files": "Files checked", "ok": "Compliant",
           "ko": "Not compliant (TTN will reject them)", "warn": "Compliant with points to review",
           "first": "Fix first", "problem": "Problem", "count": "Files", "fix": "Fix",
           "per_file": "Per-file detail", "file": "File", "verdict": "Verdict", "codes": "Codes",
           "v_ok": "compliant", "v_ko": "rejected", "v_warn": "to review", "none": "No problem detected."},
}


@dataclass
class Audit:
    results: list[Result] = field(default_factory=list)

    @property
    def rejected(self) -> list[Result]:
        return [r for r in self.results if not r.valid]

    @property
    def to_review(self) -> list[Result]:
        return [r for r in self.results if r.valid and r.warnings]

    @property
    def clean(self) -> list[Result]:
        return [r for r in self.results if r.valid and not r.warnings]

    def ranking(self) -> list[tuple[str, int]]:
        """Codes ordered by the number of files they affect, errors first."""
        files = Counter()
        severity = {}
        for result in self.results:
            for finding in result.findings:
                if finding.severity != "info":
                    severity[finding.code] = finding.severity
            files.update({f.code for f in result.findings if f.severity != "info"})
        return sorted(files.items(), key=lambda item: (severity[item[0]] != "error", -item[1], item[0]))

    def to_dict(self) -> dict:
        return {
            "files": len(self.results),
            "compliant": len(self.clean),
            "to_review": len(self.to_review),
            "rejected": len(self.rejected),
            "ranking": [{"code": code, "files": count} for code, count in self.ranking()],
            "results": [r.to_dict() for r in self.results],
        }


def collect(paths: list[Path]) -> list[Path]:
    """Expand folders into the XML files they contain (recursively)."""
    files: list[Path] = []
    for path in paths:
        files += sorted(path.rglob("*.xml")) if path.is_dir() else [path]
    return files


def audit(paths: list[Path], lang: str = "fr") -> Audit:
    return Audit([check(path, lang=lang) for path in collect(paths)])


def render_markdown(report: Audit, lang: str = "fr") -> str:
    t = _T.get(lang, _T["fr"])
    out = [f"# {t['title']}", "",
           f"- {t['files']} : **{len(report.results)}**",
           f"- {t['ok']} : **{len(report.clean)}**",
           f"- {t['warn']} : **{len(report.to_review)}**",
           f"- {t['ko']} : **{len(report.rejected)}**", ""]
    ranking = report.ranking()
    if not ranking:
        return "\n".join(out + [t["none"]])
    sample = {f.code: f for r in report.results for f in r.findings}
    out += [f"## {t['first']}", "", f"| {t['problem']} | {t['count']} | {t['fix']} |", "|---|---|---|"]
    for code, count in ranking:
        finding = sample[code]
        fix = explain(finding, lang).get("fix", "").replace("|", "/")
        out.append(f"| `{code}` {finding.message.replace('|', '/')} | {count} | {fix} |")
    out += ["", f"## {t['per_file']}", "", f"| {t['file']} | {t['verdict']} | {t['codes']} |", "|---|---|---|"]
    for result in report.results:
        verdict = t["v_ko"] if not result.valid else t["v_warn"] if result.warnings else t["v_ok"]
        codes = ", ".join(sorted({f.code for f in result.findings if f.severity != "info"}))
        out.append(f"| {Path(result.source).name} | {verdict} | {codes} |")
    return "\n".join(out)
