from teif_checker.web import store
from teif_checker.web.reporting import MAX_BYTES

from .webclient import client
from .workspace import workspace  # noqa: F401


def test_import_stores_the_invoice_and_returns_its_summary(valid_xml):
    response = client.post("/api/invoices?name=a.xml", content=valid_xml.encode())
    assert response.status_code == 201
    invoice = response.json()["invoice"]
    assert invoice["name"] == "a.xml" and invoice["status"] == "compliant"
    assert invoice["number"] == "FA-2026-00042" and invoice["customer"] == "STE CLIENT EXEMPLE SA"
    assert store.counts()["all"] == 1


def test_a_rejected_invoice_is_stored_as_rejected(valid_xml):
    invoice = client.post("/api/invoices", content=valid_xml.replace(">800.000<", ">800,000<").encode()).json()["invoice"]
    assert invoice["status"] == "rejected" and invoice["errors"] == 1


def test_a_file_that_is_not_teif_is_kept_as_rejected_not_refused():
    invoice = client.post("/api/invoices?name=x.xml", content=b"<Invoice/>").json()["invoice"]
    assert invoice["status"] == "rejected" and invoice["number"] == ""


def test_empty_and_oversized_files_are_refused():
    assert client.post("/api/invoices", content=b"  ").status_code == 422
    assert client.post("/api/invoices", content=b"x" * (MAX_BYTES + 1)).status_code == 413
    assert store.counts()["all"] == 0
