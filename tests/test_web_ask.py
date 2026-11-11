import pytest

from teif_checker.web.reporting import report_for

from .webclient import client


@pytest.fixture
def report(valid_xml):
    return report_for(valid_xml.replace(">800.000<", ">800,000<").encode(), "fr")


def test_health_reports_the_agent_mode(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    assert client.get("/api/health").json()["agent"] == "offline"
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test")
    assert client.get("/api/health").json()["agent"] == "ai"


def test_ask_about_the_selected_finding(report, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    selected = next(f["id"] for f in report["findings"] if f["code"] == "E_XSD_005")
    reply = client.post("/api/ask", json={"question": "Pourquoi ?", "report": report, "selected": selected}).json()
    assert reply["mode"] == "offline" and "virgule" in reply["answer"]


def test_ask_in_english(report, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    reply = client.post("/api/ask", json={"question": "Why?", "report": report, "selected": 0, "lang": "en"}).json()
    assert "not configured" in reply["answer"]


def test_ask_validates_its_input(report):
    assert client.post("/api/ask", json={"question": "", "report": report}).status_code == 422
    assert client.post("/api/ask", json={"question": "x" * 1001, "report": report}).status_code == 422
    assert client.post("/api/ask", json={"question": "ok", "report": {"findings": "nope"}}).status_code == 422
