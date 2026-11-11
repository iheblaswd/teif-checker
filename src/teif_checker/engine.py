"""Runs every layer and returns one result.

Layers run in order (XML, schema, business rules). A document that cannot be
parsed stops at the first layer; otherwise every layer runs, so one call
reports everything instead of one problem per attempt.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from . import loader, rules, schema
from .model import ERROR, WARNING, Finding, RuleInfo


@dataclass
class Result:
    findings: list[Finding] = field(default_factory=list)
    signed: bool = False
    source: str = ""

    @property
    def errors(self) -> list[Finding]:
        return [f for f in self.findings if f.severity == ERROR]

    @property
    def warnings(self) -> list[Finding]:
        return [f for f in self.findings if f.severity == WARNING]

    @property
    def valid(self) -> bool:
        """True when nothing would make TTN reject the invoice."""
        return not self.errors

    def codes(self) -> list[str]:
        return [f.code for f in self.findings]

    def to_dict(self) -> dict[str, Any]:
        return {
            "source": self.source,
            "valid": self.valid,
            "signed": self.signed,
            "errors": len(self.errors),
            "warnings": len(self.warnings),
            "findings": [f.to_dict() for f in self.findings],
        }


def catalogue() -> dict[str, RuleInfo]:
    """Every rule the engine knows, keyed by code."""
    known: dict[str, RuleInfo] = {**loader.RULES, **schema.RULES}
    for module in rules.discover():
        known.update(module.RULES)
    return known


def check(source: bytes | str | Path, lang: str = "fr") -> Result:
    name = str(source) if isinstance(source, Path) else ""
    doc, findings = loader.load(source, lang=lang)
    if doc is None:
        return Result(findings=findings, source=name)
    findings += schema.check(doc)
    if doc.root.tag == "TEIF":  # business rules only make sense on a TEIF document
        for module in rules.discover():
            findings += module.check(doc)
    findings.sort(key=lambda f: (f.line or 0, f.code))
    return Result(findings=findings, signed=doc.signed, source=name)
