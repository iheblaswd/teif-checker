from teif_checker.engine import catalogue, check
from teif_checker.explain import catalogue as explanations
from teif_checker.explain import explain, render_markdown


def test_every_rule_has_an_explanation_in_both_languages():
    known, explained = set(catalogue()), explanations()
    assert known == set(explained)
    for code, entry in explained.items():
        for lang in ("fr", "en"):
            assert entry[lang]["why"] and entry[lang]["fix"], f"{code}/{lang}"


def test_explanations_avoid_xml_jargon():
    for code, entry in explanations().items():
        if code.startswith(("E_XSD", "E_SIG", "E_STRUCT", "W_STRUCT", "W_AMT_004", "W_SPEC")):
            continue  # these necessarily name a technical item
        assert "xpath" not in entry["fr"]["why"].lower() and "<" not in entry["fr"]["why"], code


def test_explain_a_finding(valid_xml):
    result = check(valid_xml.replace(">800.000<", ">800,000<"))
    detail = explain(result.errors[0])
    assert "virgule" in detail["why"] and "point" in detail["fix"]


def test_markdown_report_groups_and_deduplicates(valid_xml):
    xml = valid_xml.replace('lang="fr"', 'lang="tn"')  # same defect on three lines
    report = render_markdown(check(xml))
    assert report.count("E_XSD_004") == 1 and "(3 fois)" in report
    assert "Comment corriger" in report and "Bloquant" in report


def test_markdown_report_in_english(valid_xml):
    report = render_markdown(check(valid_xml.replace(">190.000<", ">180.000<"), lang="en"), "en")
    assert "How to fix" in report and "inferred" in report.lower()


def test_clean_invoice_report(valid_xml):
    assert "Aucune erreur bloquante" in render_markdown(check(valid_xml))
