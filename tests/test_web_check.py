from teif_checker.web.reporting import MAX_BYTES

from .webclient import client

COMMA = (">800.000<", ">800,000<")


def test_check_returns_findings_with_explanation_and_excerpt(valid_xml):
    report = client.post("/api/check", content=valid_xml.replace(*COMMA).encode()).json()
    assert report["valid"] is False and report["errors"] == 1
    finding = next(f for f in report["findings"] if f["code"] == "E_XSD_005")
    assert finding["why"] and finding["fix"] and "800,000" in finding["excerpt"]
    assert [f["id"] for f in report["findings"]] == list(range(len(report["findings"])))


def test_check_in_english(valid_xml):
    report = client.post("/api/check?lang=en", content=valid_xml.replace(*COMMA).encode()).json()
    finding = next(f for f in report["findings"] if f["code"] == "E_XSD_005")
    assert "decimal dot" in finding["message"] and "decimal separator" in finding["why"]


def test_unknown_language_falls_back_to_french(valid_xml):
    report = client.post("/api/check?lang=xx", content=valid_xml.encode()).json()
    assert report["valid"] and "signée" in report["findings"][0]["message"]


def test_garbage_is_a_report_not_a_crash():
    report = client.post("/api/check", content=b"not xml at all").json()
    assert report["valid"] is False and report["findings"][0]["code"] == "E_XML_001"


def test_oversized_upload_is_refused():
    assert client.post("/api/check", content=b"x" * (MAX_BYTES + 1)).status_code == 413
