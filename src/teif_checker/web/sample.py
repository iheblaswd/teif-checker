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
