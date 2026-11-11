import pytest

from teif_checker.web.offline import offline_answer
from teif_checker.web.reporting import report_for


@pytest.fixture
def report(valid_xml):
    xml = valid_xml.replace(">800.000<", ">800,000<").replace("7654321CAM000", "7654312CAM000")
    return report_for(xml.encode(), "fr")


def pick(report, code):
    return next(f for f in report["findings"] if f["code"] == code)


def test_explains_the_selected_finding(report):
    text = offline_answer(report, pick(report, "E_XSD_005"))
    assert "virgule" in text and "Comment corriger" in text


def test_says_it_is_not_the_ai_agent(report):
    assert "catalogue" in offline_answer(report, pick(report, "E_XSD_005"))
    assert "not configured" in offline_answer(report, pick(report, "E_XSD_005"), "en")


def test_without_selection_it_summarises(report):
    assert "1 erreur" in offline_answer(report, None)


def test_flags_inferred_checks(report):
    assert "aucun texte" in offline_answer(report, pick(report, "W_MF_003"))
    assert "no text mandates" in offline_answer(report, pick(report, "W_MF_003"), "en")


def test_clean_invoice():
    assert "aucun problème" in offline_answer({"findings": []}, None)
