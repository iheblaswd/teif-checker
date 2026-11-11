"""Importing an invoice into the workspace: check it, summarise it, store it."""

from __future__ import annotations

from typing import Any

from . import store, summary
from .reporting import report_for


def verdict(xml: bytes, lang: str = "fr") -> tuple[dict[str, Any], dict[str, Any]]:
    """``(report, stored fields)`` for an invoice."""
    report = report_for(xml, lang)
    fields = {
        "status": summary.status_of(report),
        "errors": report["errors"],
        "warnings": report["warnings"],
        "signed": report["signed"],
        "filed": summary.filed_with_ttn(xml),
    }
    return report, fields


def import_invoice(name: str, xml: bytes, lang: str = "fr") -> dict[str, Any]:
    """Check ``xml`` and add it to the workspace. Returns the stored summary."""
    _, fields = verdict(xml, lang)
    return store.add(name or "facture.xml", xml, {**summary.describe(xml), **fields})
