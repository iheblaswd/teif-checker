from teif_checker import referentials
from teif_checker.rules import payment

from .conftest import run


def test_reference_invoice(valid_xml):
    assert run(payment, valid_xml) == []


def test_unknown_payment_codes(valid_xml):
    assert run(payment, valid_xml.replace(">I-114<", ">I-999<")) == ["E_REF_001"]
    assert run(payment, valid_xml.replace(">I-121<", ">I-129<")) == ["E_REF_002"]
    assert run(payment, valid_xml.replace(">I-135<", ">CHQ<")) == ["E_REF_003"]


def test_guide_only_code_is_flagged_as_official(valid_xml):
    assert run(payment, valid_xml.replace('code="I-1601"', 'code="I-1604"')) == ["W_SPEC_001"]


def test_referential_lookups():
    assert referentials.label("I-1602") == "TVA"
    assert referentials.label("I-1604") == "Retenue à la source"
    assert referentials.label("I-000") is None
    assert referentials.codes("I-13")[0] == "I-131" and len(referentials.codes("I-13")) == 7
