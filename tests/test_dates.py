import pytest

from teif_checker.rules import dates

from .conftest import run

DUE = '<DateText functionCode="I-32" format="ddMMyy">021226</DateText>'


def test_reference_invoice(valid_xml):
    assert run(dates, valid_xml) == []


@pytest.mark.parametrize("value,code", [
    ("2026-11-02", "E_DATE_001"), ("02112026", "E_DATE_001"), ("O21126", "E_DATE_001"),
    ("021326", "E_DATE_002"), ("310226", "E_DATE_002"),
])
def test_bad_dates(valid_xml, value, code):
    assert code in run(dates, valid_xml.replace(">021126<", f">{value}<"))


def test_date_with_time(valid_xml):
    good = DUE.replace("ddMMyy", "ddMMyyHHmm").replace("021226", "0212261430")
    bad = good.replace("0212261430", "0212262530")
    assert run(dates, valid_xml.replace(DUE, good)) == []
    assert run(dates, valid_xml.replace(DUE, bad)) == ["E_DATE_002"]


def test_period(valid_xml):
    period = '<DateText functionCode="I-36" format="ddMMyy-ddMMyy">{}</DateText>'
    assert run(dates, valid_xml.replace(DUE, period.format("011126-301126"))) == []
    assert run(dates, valid_xml.replace(DUE, period.format("301126-011126"))) == ["E_DATE_003"]
    assert run(dates, valid_xml.replace(DUE, period.format("011126"))) == ["E_DATE_001"]


def test_due_date_before_issue_date(valid_xml):
    assert run(dates, valid_xml.replace(">021226<", ">011026<")) == ["W_DATE_004"]


def test_year_first_date_is_caught_as_implausible(valid_xml):
    # 261102 read as ddMMyy is 26 November 2002: a real date, so only
    # plausibility can catch it.
    assert "W_DATE_005" in run(dates, valid_xml.replace(">021126<", ">261102<"))


def test_future_issue_date(valid_xml):
    xml = valid_xml.replace(">021126<", ">021160<").replace(">021226<", ">021260<")
    assert run(dates, xml) == ["W_DATE_005"]
