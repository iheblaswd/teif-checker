from teif_checker.rules import amounts

from .conftest import run

BASE = 'amountTypeCode="I-177">\n            <Amount currencyIdentifier="TND">1000.000'
TAX = 'amountTypeCode="I-178">\n            <Amount currencyIdentifier="TND">190.000'


def test_reference_invoice(valid_xml):
    assert run(amounts, valid_xml) == []


def test_non_numeric_rate(valid_xml):
    assert "E_NUM_001" in run(amounts, valid_xml.replace("<TaxRate>19</TaxRate>", "<TaxRate>19%</TaxRate>"))


def test_total_including_tax(valid_xml):
    assert run(amounts, valid_xml.replace(">1191.000<", ">1190.000<")) == ["W_AMT_001"]


def test_tax_is_base_times_rate(valid_xml):
    assert "W_AMT_002" in run(amounts, valid_xml.replace(">190.000<", ">180.000<"))


def test_one_millime_of_rounding_is_tolerated(valid_xml):
    xml = valid_xml.replace(">190.000<", ">190.001<").replace(">1191.000<", ">1191.001<")
    assert run(amounts, xml) == []


def test_lines_sum(valid_xml):
    assert run(amounts, valid_xml.replace(">800.000<", ">700.000<")) == ["W_AMT_003"]


def test_swapped_base_and_tax_is_named_as_such(valid_xml):
    assert BASE in valid_xml and TAX in valid_xml
    xml = (valid_xml.replace(BASE, BASE.replace("I-177", "I-17X"))
           .replace(TAX, TAX.replace("I-178", "I-177")).replace("I-17X", "I-178"))
    # Only the swap is reported: the total is still judged with the real tax.
    assert run(amounts, xml) == ["W_AMT_004"]


def test_number_parsing():
    assert amounts.number("1250.500") is not None
    assert amounts.number("1 250,5") is None and amounts.number("NaN") is None
