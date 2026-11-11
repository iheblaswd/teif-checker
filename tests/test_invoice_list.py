from .webclient import client
from .workspace import workspace  # noqa: F401


def add(xml, name):
    return client.post(f"/api/invoices?name={name}", content=xml.encode()).json()["invoice"]


def test_empty_workspace():
    assert client.get("/api/invoices").json() == {
        "invoices": [], "counts": {"rejected": 0, "review": 0, "compliant": 0, "all": 0}}


def test_list_is_newest_first_with_counts(valid_xml):
    add(valid_xml, "ok.xml")
    add(valid_xml.replace(">800.000<", ">800,000<"), "ko.xml")
    body = client.get("/api/invoices").json()
    assert [i["name"] for i in body["invoices"]] == ["ko.xml", "ok.xml"]
    assert body["counts"] == {"rejected": 1, "review": 0, "compliant": 1, "all": 2}
    assert "xml" not in body["invoices"][0]


def test_filter_by_verdict_keeps_the_global_counts(valid_xml):
    add(valid_xml, "ok.xml")
    add(valid_xml.replace(">800.000<", ">800,000<"), "ko.xml")
    body = client.get("/api/invoices?status=rejected").json()
    assert [i["name"] for i in body["invoices"]] == ["ko.xml"] and body["counts"]["all"] == 2
