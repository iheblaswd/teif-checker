"""What the invoice list shows about a file: who, how much, and where it stands."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from ..loader import load
from ..model import DS_NS

JOURNEY = ("generated", "checked", "signed", "filed")


def _text(root, xpath: str) -> str:
    found = root.xpath(xpath, namespaces={"ds": DS_NS})
    if not found:
        return ""
    node = found[0]
    return (node if isinstance(node, str) else node.text or "").strip()


def describe(xml: bytes) -> dict[str, str]:
    """Number, customer, total and date read from the file ('' when absent)."""
    doc, _ = load(xml)
    if doc is None or doc.root.tag != "TEIF":
        return {"number": "", "customer": "", "total": "", "currency": "", "issued": ""}
    root = doc.root
    issued = _text(root, "/TEIF/InvoiceBody/Dtm/DateText[@functionCode='I-31']")
    try:
        issued = datetime.strptime(issued[:6], "%d%m%y").date().isoformat()
    except ValueError:
        issued = ""
    amount = "/TEIF/InvoiceBody/InvoiceMoa/AmountDetails/Moa[@amountTypeCode='I-180']/Amount"
    return {
        "number": _text(root, "/TEIF/InvoiceBody/Bgm/DocumentIdentifier")[:80],
        "customer": _text(root, "/TEIF/InvoiceBody/PartnerSection/PartnerDetails"
                                "[@functionCode='I-64' or @functionCode='I-61']/Nad/PartnerName")[:120],
        "total": _text(root, amount)[:30],
        "currency": _text(root, amount + "/@currencyIdentifier")[:3],
        "issued": issued,
    }


def filed_with_ttn(xml: bytes) -> bool:
    """True when the file carries TTN's validation reference (RefTtnVal).

    TTN adds it once it has accepted and registered the invoice, so its
    presence is the only evidence of filing a file can give.
    """
    doc, _ = load(xml)
    return doc is not None and bool(doc.root.xpath("/TEIF/RefTtnVal"))


def status_of(report: dict[str, Any]) -> str:
    if not report.get("valid"):
        return "rejected"
    return "review" if report.get("warnings") else "compliant"


def journey(summary: dict[str, Any]) -> list[dict[str, str]]:
    """Where the invoice stands on its way to TTN, from what the file shows.

    Each step is ``done``, ``blocked`` or ``todo``. A rejected invoice is
    blocked at the check; signing and filing are read from the file itself.
    """
    blocked = summary.get("status") == "rejected"
    signed, filed = bool(summary.get("signed")), bool(summary.get("filed"))
    return [
        {"step": "generated", "state": "done"},
        {"step": "checked", "state": "blocked" if blocked else "done"},
        {"step": "signed", "state": "done" if signed else "todo"},
        {"step": "filed", "state": "done" if filed else "todo"},
    ]
