"""The customers found in the workspace, and which customer records need fixing.

Nothing is stored about customers: the view is rebuilt from the imported
invoices each time, so it always matches them.
"""

from __future__ import annotations

from decimal import Decimal, InvalidOperation
from typing import Any

from ..loader import load
from . import store
from .importing import verdict

# Problems that come from the customer's record, not from the invoice itself.
RECORD_CODES = ("W_PARTY_004", "W_PARTY_005")
IDENTIFIER_CODES = ("W_MF_003", "E_MF_001", "W_MF_002")
_BUYER = ("/TEIF/InvoiceBody/PartnerSection/PartnerDetails"
          "[@functionCode='I-64' or @functionCode='I-61']/Nad/")


def _buyer(xml: bytes) -> tuple[str, str]:
    """``(identifier, name)`` of the invoice's customer ('' when absent)."""
    doc, _ = load(xml)
    if doc is None or doc.root.tag != "TEIF":
        return "", ""
    return (doc.text(doc.first(_BUYER + "PartnerIdentifier")), doc.text(doc.first(_BUYER + "PartnerName")))


def _concerns_customer(finding: dict[str, Any], identifier: str) -> bool:
    if finding["code"] in RECORD_CODES:
        return True
    return finding["code"] in IDENTIFIER_CODES and bool(identifier) and finding.get("value") == identifier


def clients(lang: str = "fr") -> dict[str, Any]:
    found: dict[tuple[str, str], dict[str, Any]] = {}
    for invoice, xml in store.documents():
        identifier, name = _buyer(xml)
        report, fields = verdict(xml, lang)
        key = (identifier, name.casefold()) if identifier or name else ("", "")
        client = found.setdefault(key, {
            "name": name, "identifier": identifier, "invoices": [], "rejected": 0, "review": 0,
            "compliant": 0, "totals": {}, "issues": {}})
        client["invoices"].append({"id": invoice["id"], "label": invoice["number"] or invoice["name"],
                                   "status": fields["status"]})
        client[fields["status"]] += 1
        try:
            if invoice["total"]:
                currency = invoice["currency"] or ""
                client["totals"][currency] = client["totals"].get(currency, Decimal(0)) + Decimal(invoice["total"])
        except InvalidOperation:
            pass  # an unreadable amount is already reported on the invoice
        for finding in report["findings"]:
            if _concerns_customer(finding, identifier):
                client["issues"].setdefault(finding["code"], {
                    "code": finding["code"], "severity": finding["severity"],
                    "message": finding["message"], "fix": finding["fix"]})
    rows = []
    for client in found.values():
        client["issues"] = list(client["issues"].values())
        client["totals"] = [{"currency": currency, "total": str(total)}
                            for currency, total in sorted(client["totals"].items())]
        client["count"] = len(client["invoices"])
        rows.append(client)
    # Records to fix first, then the customers with the most invoices.
    rows.sort(key=lambda c: (not c["issues"], -c["count"], c["name"].casefold()))
    return {"clients": rows, "to_fix": sum(bool(c["issues"]) for c in rows)}
