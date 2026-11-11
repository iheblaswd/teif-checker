"""A demo invoice with typical defects, so the interface can be tried in one click."""

from __future__ import annotations

from pathlib import Path

_BASE = Path(__file__).parent / "sample-invoice.xml"


def sample_invoice() -> str:
    """The clean reference invoice with three seeded defects.

    A decimal comma (TTN rejects it), a typo in the customer's matricule and a
    stamp duty left out of the total (both accepted by TTN, both wrong).
    """
    xml = _BASE.read_text(encoding="utf-8")
    for old, new in ((">800.000<", ">800,000<"),
                     ("7654321CAM000", "7654312CAM000"),
                     (">1191.000<", ">1190.000<")):
        assert old in xml, f"sample defect target missing: {old}"
        xml = xml.replace(old, new)
    return xml


# name, invoice number, customer, replacements applied to the clean invoice
SAMPLE_SET = (
    ("FA-2026-00042.xml", "FA-2026-00042", "STE CLIENT EXEMPLE SA",
     ((">800.000<", ">800,000<"), ("7654321CAM000", "7654312CAM000"), (">1191.000<", ">1190.000<"))),
    ("FA-2026-00041.xml", "FA-2026-00041", "PHARMACIE EL AMAL", ((">021226<", ">011026<"),)),
    ("FA-2026-00040.xml", "FA-2026-00040", "HOTEL CARTHAGE SA", ()),
    ("FA-2026-00039.xml", "FA-2026-00039", "STE CLIENT EXEMPLE SA",
     ((">200.000<", ">200,000<"), ("7654321CAM000", "7654312CAM000"))),
    ("FA-2026-00038.xml", "FA-2026-00038", "GARAGE SLIM", ()),
)


def sample_set() -> list[tuple[str, str]]:
    """Five fictitious invoices: two rejected, one to review, two compliant."""
    base = _BASE.read_text(encoding="utf-8")
    out = []
    for name, number, customer, changes in SAMPLE_SET:
        xml = base.replace("FA-2026-00042", number).replace("STE CLIENT EXEMPLE SA", customer)
        for old, new in changes:
            assert old in xml, f"sample defect target missing: {old}"
            xml = xml.replace(old, new)
        out.append((name, xml))
    return out
