from teif_checker import schema
from teif_checker.loader import load


def codes(xml: str) -> list[str]:
    doc, _ = load(xml)
    return [f.code for f in schema.check(doc)]


def test_reference_invoice_is_schema_valid(valid_xml):
    assert codes(valid_xml) == []


def test_wrong_root():
    assert codes("<Invoice/>") == ["E_XSD_001"]


def test_missing_required_attribute(valid_xml):
    assert codes(valid_xml.replace(' version="1.8.8"', "")) == ["E_XSD_002"]


def test_element_out_of_order(valid_xml):
    xml = valid_xml.replace("<DocumentIdentifier>FA-2026-00042</DocumentIdentifier>", "")
    assert codes(xml) == ["E_XSD_003"]


def test_value_outside_code_list_names_the_allowed_values(valid_xml):
    doc, _ = load(valid_xml.replace('code="I-11"', 'code="I-99"'))
    (finding,) = schema.check(doc)
    assert finding.code == "E_XSD_004" and finding.value == "I-99"
    assert "I-11" in finding.message and finding.line == 10


def test_decimal_comma_is_a_pattern_error(valid_xml):
    assert codes(valid_xml.replace(">800.000<", ">800,000<")) == ["E_XSD_005"]


def test_length_limits(valid_xml):
    assert codes(valid_xml.replace(">FA-2026-00042<", "><")) == ["E_XSD_006"]
    assert codes(valid_xml.replace("FA-2026-00042", "9" * 80)) == ["E_XSD_007"]


def test_every_schema_error_is_reported_at_once(valid_xml):
    xml = valid_xml.replace('code="I-11"', 'code="I-99"').replace(">800.000<", ">800,000<")
    assert sorted(codes(xml)) == ["E_XSD_004", "E_XSD_005"]


def test_identifier_assertions_are_left_to_the_tax_id_rule(valid_xml):
    assert codes(valid_xml.replace("1234567RAM000", "123")) == []


def test_newer_version_is_a_warning_not_a_rejection(valid_xml):
    from teif_checker.engine import check
    result = check(valid_xml.replace('version="1.8.8"', 'version="1.8.9"'))
    assert result.valid and [f.code for f in result.warnings] == ["W_VER_001"]
    assert "1.8.9" in result.warnings[0].message and "1.8.8" in result.warnings[0].message


def test_newer_version_still_gets_every_other_check(valid_xml):
    xml = valid_xml.replace('version="1.8.8"', 'version="1.8.9"').replace(">800.000<", ">800,000<")
    assert sorted(codes(xml)) == ["E_XSD_005", "W_VER_001"]


def test_unknown_or_older_version_is_still_an_error(valid_xml):
    assert codes(valid_xml.replace('version="1.8.8"', 'version="1.7.0"')) == ["E_XSD_004"]
    assert codes(valid_xml.replace('version="1.8.8"', 'version="latest"')) == ["E_XSD_004"]
