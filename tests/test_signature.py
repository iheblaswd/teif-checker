from pathlib import Path

import pytest

from teif_checker.engine import check
from teif_checker.rules import signature

from .conftest import FIXTURES, run


@pytest.fixture
def signed_xml() -> str:
    return (FIXTURES / "signed-invoice.xml").read_text(encoding="utf-8")


def test_unsigned_invoice_is_only_an_information(valid_xml):
    assert run(signature, valid_xml) == ["I_SIG_000"]
    assert check(valid_xml).valid


def test_structurally_valid_signature(signed_xml):
    assert run(signature, signed_xml) == []
    result = check(signed_xml)
    assert result.valid and result.signed and result.findings == []


@pytest.mark.parametrize("old,new,code", [
    ('Id="SigFrs"', 'Id="Signature1"', "E_SIG_002"),
    ('CanonicalizationMethod Algorithm="http://www.w3.org/2001/10/xml-exc-c14n#"',
     'CanonicalizationMethod Algorithm="http://www.w3.org/TR/2001/REC-xml-c14n-20010315"', "E_SIG_003"),
    ("xmldsig-more#rsa-sha256", "xmldsig#rsa-sha1", "E_SIG_004"),
    ("xmlenc#sha256", "xmldsig#sha1", "E_SIG_005"),
    ('Id="r-id-frs"', 'Id="ref-1"', "E_SIG_006"),
    ('URI="#xades-SigFrs"', 'URI="#other"', "E_SIG_007"),
    ("2026-11-02T10:15:00Z", "02/11/2026", "E_SIG_009"),
])
def test_signature_defects(signed_xml, old, new, code):
    assert old in signed_xml
    assert code in run(signature, signed_xml.replace(old, new))


def test_missing_certificate(signed_xml):
    start = signed_xml.index("<ds:X509Certificate>")
    end = signed_xml.index("</ds:X509Certificate>") + len("</ds:X509Certificate>")
    xml = signed_xml[:start] + "<ds:X509SubjectName>CN=x</ds:X509SubjectName>" + signed_xml[end:]
    assert run(signature, xml) == ["E_SIG_008"]


def test_two_supplier_signatures(signed_xml):
    start = signed_xml.index("  <ds:Signature")
    block = signed_xml[start:signed_xml.index("</TEIF>")]
    assert "E_SIG_001" in run(signature, signed_xml.replace("</TEIF>", block + "</TEIF>"))
