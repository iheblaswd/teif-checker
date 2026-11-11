import pytest

from teif_checker.web import store, summary
from teif_checker.web.reporting import report_for


@pytest.fixture(autouse=True)
def workspace(tmp_path, monkeypatch):
    monkeypatch.setenv("TEIF_DATA_DIR", str(tmp_path))


def entry(xml: str) -> dict:
    data = xml.encode()
    report = report_for(data)
    return {**summary.describe(data), "status": summary.status_of(report), "errors": report["errors"],
            "warnings": report["warnings"], "signed": report["signed"], "filed": summary.filed_with_ttn(data)}


def test_describe_reads_number_customer_total_and_date(valid_xml):
    assert summary.describe(valid_xml.encode()) == {
        "number": "FA-2026-00042", "customer": "STE CLIENT EXEMPLE SA",
        "total": "1191.000", "currency": "TND", "issued": "2026-11-02"}


def test_describe_survives_garbage():
    assert summary.describe(b"not xml")["number"] == ""
    assert summary.describe(b"<Invoice/>")["customer"] == ""


def test_add_list_get_delete(valid_xml):
    row = store.add("a.xml", valid_xml.encode(), entry(valid_xml))
    assert row["id"] and row["status"] == "compliant" and row["signed"] is False
    assert [r["name"] for r in store.list_all()] == ["a.xml"]
    found, xml = store.get(row["id"])
    assert found["number"] == "FA-2026-00042" and xml == valid_xml.encode()
    assert store.delete(row["id"]) and store.get(row["id"]) is None and not store.delete(row["id"])


def test_filter_and_counts(valid_xml):
    store.add("ok.xml", valid_xml.encode(), entry(valid_xml))
    bad = valid_xml.replace(">800.000<", ">800,000<")
    store.add("ko.xml", bad.encode(), entry(bad))
    review = valid_xml.replace("FA-2026-00042", "FA/2026/00042")
    store.add("rv.xml", review.encode(), entry(review))
    assert store.counts() == {"rejected": 1, "review": 1, "compliant": 1, "all": 3}
    assert [r["name"] for r in store.list_all("rejected")] == ["ko.xml"]
    assert [r["name"] for r in store.list_all()] == ["rv.xml", "ko.xml", "ok.xml"]  # newest first
    assert len(store.list_all("nonsense")) == 3


def test_journey_follows_the_file(valid_xml):
    steps = lambda s: [step["state"] for step in summary.journey(s)]
    assert steps({"status": "compliant"}) == ["done", "done", "todo", "todo"]
    assert steps({"status": "rejected"}) == ["done", "blocked", "todo", "todo"]
    assert steps({"status": "review", "signed": True, "filed": True}) == ["done", "done", "done", "done"]


def test_filing_is_read_from_the_ttn_reference(valid_xml):
    assert summary.filed_with_ttn(valid_xml.encode()) is False
    with_ref = valid_xml.replace("</TEIF>", "<RefTtnVal>x</RefTtnVal></TEIF>")
    assert summary.filed_with_ttn(with_ref.encode()) is True


def test_workspace_is_a_local_file(tmp_path, valid_xml):
    store.add("a.xml", valid_xml.encode(), entry(valid_xml))
    assert (tmp_path / "workspace.db").is_file()
    assert store.clear() == 1 and store.counts()["all"] == 0
