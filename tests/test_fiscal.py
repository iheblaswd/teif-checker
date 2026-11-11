from teif_checker.rules import fiscal

from .conftest import run


def test_reference_invoice(valid_xml):
    assert run(fiscal, valid_xml) == []


def test_abolished_vat_rate(valid_xml):
    assert run(fiscal, valid_xml.replace("<TaxRate>19</TaxRate>", "<TaxRate>18</TaxRate>")) == ["W_FISC_001"]


def test_reduced_rates_are_accepted(valid_xml):
    for rate in ("7", "13", "0"):
        assert run(fiscal, valid_xml.replace("<TaxRate>19</TaxRate>", f"<TaxRate>{rate}</TaxRate>")) == []


def test_stamp_duty_amount(valid_xml):
    assert run(fiscal, valid_xml.replace(">1.000</Amount>", ">0.600</Amount>")) == ["W_FISC_003"]


def test_missing_stamp_duty(valid_xml):
    xml = valid_xml.replace('code="I-1601"', 'code="I-1603"')
    assert run(fiscal, xml) == ["W_FISC_002"]


def test_no_stamp_duty_expected_on_export_invoice(valid_xml):
    xml = valid_xml.replace('code="I-1601"', 'code="I-1603"').replace('code="I-11"', 'code="I-15"')
    assert run(fiscal, xml) == []


def test_parameters_are_dated():
    params = fiscal.parameters()
    assert params["reviewed"] and 19 in params["vat_rates"]
