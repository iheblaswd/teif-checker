from pathlib import Path

import pytest

from teif_checker.loader import load

FIXTURES = Path(__file__).parent.parent / "fixtures"


@pytest.fixture
def valid_xml() -> str:
    return (FIXTURES / "valid-invoice.xml").read_text(encoding="utf-8")


def run(rule_module, xml: str, lang: str = "fr") -> list[str]:
    """Codes one rule module raises on ``xml``."""
    doc, _ = load(xml, lang=lang)
    assert doc is not None, "test document must be well-formed"
    return [finding.code for finding in rule_module.check(doc)]
