"""Tunisian tax sanity checks.

These go beyond the TEIF format: a file can be perfectly valid for TTN and
still carry a tax mistake that costs the buyer the right to deduct VAT. The
parameters live in ``data/fiscal_tn.json`` because they change with finance
laws. Everything here is a warning: tax law has exceptions (exports,
suspension regimes, exempt activities) that a file alone cannot reveal.
"""

from __future__ import annotations

import json
from decimal import Decimal
from functools import lru_cache
from pathlib import Path

from ..model import WARNING, Document, Finding, RuleInfo
from .amounts import tax_details

LAYER = "fiscal"

RULES = {
    "W_FISC_001": RuleInfo(WARNING, LAYER, "Code de la TVA (taux en vigueur)", inferred=True,
        fr="Le taux de TVA {rate} % n'est pas un taux en vigueur ({allowed}).",
        en="VAT rate {rate}% is not a rate in force ({allowed})."),
    "W_FISC_002": RuleInfo(WARNING, LAYER, "Droit de timbre sur les factures", inferred=True,
        fr="Aucun droit de timbre (code I-1601) sur cette facture.",
        en="No stamp duty (code I-1601) on this invoice."),
    "W_FISC_003": RuleInfo(WARNING, LAYER, "Droit de timbre sur les factures", inferred=True,
        fr="Droit de timbre de {found} TND : le montant attendu est {expected} TND.",
        en="Stamp duty of {found} TND: the expected amount is {expected} TND."),
}


@lru_cache(maxsize=1)
def parameters() -> dict:
    path = Path(__file__).parent.parent / "data" / "fiscal_tn.json"
    return json.loads(path.read_text(encoding="utf-8"))


def check(doc: Document) -> list[Finding]:
    findings: list[Finding] = []
    params = parameters()
    allowed = [Decimal(str(rate)) for rate in params["vat_rates"]]
    stamp_expected = Decimal(params["stamp_duty"])

    stamp_found = False
    for detail, code, rate, found in tax_details(doc):
        if code == "I-1602" and rate is not None and rate not in allowed:
            findings.append(doc.finding("W_FISC_001", RULES["W_FISC_001"], detail, rate=rate,
                                        allowed=", ".join(f"{r} %" for r in params["vat_rates"])))
        if code == "I-1601":
            stamp_found = True
            amount = found.get("I-178")
            if amount is not None and amount != stamp_expected:
                findings.append(doc.finding("W_FISC_003", RULES["W_FISC_003"], detail,
                                            found=f"{amount:.3f}", expected=f"{stamp_expected:.3f}"))

    doc_type = doc.first("/TEIF/InvoiceBody/Bgm/DocumentType")
    if (not stamp_found and doc_type is not None
            and doc_type.get("code") in params["stamp_duty_document_types"]):
        findings.append(doc.finding("W_FISC_002", RULES["W_FISC_002"],
                                    doc.first("/TEIF/InvoiceBody/InvoiceTax")))
    return findings
