import pytest

from teif_checker.rules import tax_id

from .conftest import run


@pytest.mark.parametrize("digits,key", [("1427326", "W"), ("0736202", "X"), ("0914089", "J")])
def test_control_key_matches_real_identifiers(digits, key):
    assert tax_id.control_key(digits) == key


def test_reference_invoice_has_no_identifier_issue(valid_xml):
    assert run(tax_id, valid_xml) == []


@pytest.mark.parametrize("bad", ["1234567R/A/M/000", "123456RAM000", "1234567OAM000", " 1234567RAM000", "1234567RAM001"])
def test_malformed_matricule(valid_xml, bad):
    assert "E_MF_001" in run(tax_id, valid_xml.replace("1234567RAM000", bad))


@pytest.mark.parametrize("legit", ["1234567RFM000", "1234567RAE001"])
def test_guide_valid_but_schema_rejected(valid_xml, legit):
    codes = run(tax_id, valid_xml.replace("1234567RAM000", legit))
    assert "E_MF_001" in codes and "W_MF_002" in codes


def test_secondary_establishment_needs_category_e(valid_xml):
    codes = run(tax_id, valid_xml.replace("1234567RAM000", "1234567RAM001"))
    assert "W_MF_002" not in codes


def test_typo_caught_by_the_control_key(valid_xml):
    from teif_checker.loader import load
    doc, _ = load(valid_xml.replace("7654321CAM000", "7654312CAM000"))
    (finding,) = tax_id.check(doc)  # header and partner carry the same typo: one finding
    assert finding.code == "W_MF_003" and "2 emplacement" in finding.message


def test_two_different_wrong_identifiers_are_two_findings(valid_xml):
    xml = valid_xml.replace("7654321CAM000", "7654312CAM000").replace("1234567RAM000", "1234567AAM000")
    assert run(tax_id, xml) == ["W_MF_003", "W_MF_003"]


def test_cin_and_residence_permit(valid_xml):
    header = '<MessageSenderIdentifier type="I-01">1234567RAM000</MessageSenderIdentifier>'
    assert "E_MF_001" in run(tax_id, valid_xml.replace(header, '<MessageSenderIdentifier type="I-02">1234567</MessageSenderIdentifier>'))
    assert "E_MF_001" not in run(tax_id, valid_xml.replace(header, '<MessageSenderIdentifier type="I-02">12345678</MessageSenderIdentifier>'))
    assert "E_MF_001" in run(tax_id, valid_xml.replace(header, '<MessageSenderIdentifier type="I-03">12345678</MessageSenderIdentifier>'))
