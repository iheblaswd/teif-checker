from teif_checker.web import store

from .webclient import client
from .workspace import workspace  # noqa: F401


def add(xml):
    return client.post("/api/invoices?name=a.xml", content=xml.encode()).json()["invoice"]["id"]


def test_detail_has_summary_journey_and_report(valid_xml):
    body = client.get(f"/api/invoices/{add(valid_xml.replace('>800.000<', '>800,000<'))}").json()
    assert body["invoice"]["status"] == "rejected"
    assert [s["state"] for s in body["journey"]] == ["done", "blocked", "todo", "todo"]
    finding = next(f for f in body["report"]["findings"] if f["code"] == "E_XSD_005")
    assert finding["fix"] and finding["count"] == 1


def test_detail_in_english(valid_xml):
    body = client.get(f"/api/invoices/{add(valid_xml.replace('>800.000<', '>800,000<'))}?lang=en").json()
    assert "decimal dot" in next(f for f in body["report"]["findings"] if f["code"] == "E_XSD_005")["message"]


def test_signed_invoice_is_one_step_further():
    from .conftest import FIXTURES
    signed = (FIXTURES / "signed-invoice.xml").read_text(encoding="utf-8")
    body = client.get(f"/api/invoices/{add(signed)}").json()
    assert [s["state"] for s in body["journey"]] == ["done", "done", "done", "todo"]


def test_stored_verdict_is_refreshed_when_the_rules_say_otherwise(valid_xml):
    invoice_id = add(valid_xml)
    store.update(invoice_id, {"status": "rejected", "errors": 9, "warnings": 0})  # a stale verdict
    assert client.get(f"/api/invoices/{invoice_id}").json()["invoice"]["status"] == "compliant"
    assert store.get(invoice_id)[0]["errors"] == 0


def test_unknown_invoice():
    assert client.get("/api/invoices/999").status_code == 404
