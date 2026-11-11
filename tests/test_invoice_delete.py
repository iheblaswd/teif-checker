from teif_checker.web import store

from .webclient import client
from .workspace import workspace  # noqa: F401


def add(xml):
    return client.post("/api/invoices", content=xml.encode()).json()["invoice"]["id"]


def test_delete_one_invoice(valid_xml):
    keep, drop = add(valid_xml), add(valid_xml)
    assert client.delete(f"/api/invoices/{drop}").json() == {"deleted": 1}
    assert [i["id"] for i in store.list_all()] == [keep]
    assert client.delete(f"/api/invoices/{drop}").status_code == 404


def test_clearing_the_workspace_needs_confirmation(valid_xml):
    add(valid_xml), add(valid_xml)
    assert client.delete("/api/invoices").status_code == 400 and store.counts()["all"] == 2
    assert client.delete("/api/invoices?confirm=all").json() == {"deleted": 2}
    assert store.counts()["all"] == 0
