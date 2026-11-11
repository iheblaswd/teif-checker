from .webclient import client


def test_sample_invoice_shows_one_error_and_three_warnings():
    xml = client.get("/api/sample").text
    report = client.post("/api/check", content=xml.encode()).json()
    assert (report["errors"], report["warnings"]) == (1, 3)
    assert {"E_XSD_005", "W_MF_003", "W_AMT_001"} <= {f["code"] for f in report["findings"]}


def test_sample_is_built_from_the_reference_invoice(valid_xml):
    from teif_checker.web.sample import _BASE
    assert _BASE.read_text(encoding="utf-8") == valid_xml
