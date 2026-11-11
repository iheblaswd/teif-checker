from .webclient import client
from .workspace import workspace  # noqa: F401


def add(xml, number, customer="STE CLIENT EXEMPLE SA"):
    xml = xml.replace("FA-2026-00042", number).replace("STE CLIENT EXEMPLE SA", customer)
    client.post(f"/api/invoices?name={number}.xml", content=xml.encode())


def test_empty_workspace():
    assert client.get("/api/clients").json() == {"clients": [], "to_fix": 0}


def test_invoices_are_grouped_by_customer_with_totals(valid_xml):
    add(valid_xml, "F1")
    add(valid_xml.replace(">800.000<", ">800,000<"), "F2")
    add(valid_xml.replace("7654321CAM000", "0736202XAM000"), "F3", "HOTEL CARTHAGE SA")
    body = client.get("/api/clients").json()
    first = next(c for c in body["clients"] if c["name"] == "STE CLIENT EXEMPLE SA")
    assert first["identifier"] == "7654321CAM000" and first["count"] == 2
    assert (first["rejected"], first["compliant"]) == (1, 1)
    assert first["totals"] == [{"currency": "TND", "total": "2382.000"}]
    assert {i["label"] for i in first["invoices"]} == {"F1", "F2"} and first["issues"] == []
    assert len(body["clients"]) == 2 and body["to_fix"] == 0


def test_a_wrong_customer_identifier_is_a_record_to_fix_listed_first(valid_xml):
    add(valid_xml, "F1", "GARAGE SLIM")
    add(valid_xml, "F2", "GARAGE SLIM")
    add(valid_xml.replace("7654321CAM000", "7654312CAM000"), "F3", "PHARMACIE EL AMAL")
    body = client.get("/api/clients").json()
    assert body["to_fix"] == 1 and body["clients"][0]["name"] == "PHARMACIE EL AMAL"
    assert [i["code"] for i in body["clients"][0]["issues"]] == ["W_MF_003"]
    assert body["clients"][0]["issues"][0]["fix"]


def test_a_wrong_seller_identifier_is_not_blamed_on_the_customer(valid_xml):
    add(valid_xml.replace("1234567RAM000", "1234567AAM000"), "F1")
    assert client.get("/api/clients").json()["clients"][0]["issues"] == []


def test_customer_without_address_and_invoice_without_customer(valid_xml):
    start = valid_xml.index("          <PartnerAdresses", valid_xml.index('functionCode="I-64"'))
    end = valid_xml.index("</PartnerAdresses>", start) + len("</PartnerAdresses>\n")
    add(valid_xml[:start] + valid_xml[end:], "F1")
    add(valid_xml.replace('functionCode="I-64"', 'functionCode="I-65"'), "F2")
    body = client.get("/api/clients").json()
    named = next(c for c in body["clients"] if c["name"])
    assert [i["code"] for i in named["issues"]] == ["W_PARTY_004"]
    unknown = next(c for c in body["clients"] if not c["name"])
    assert unknown["identifier"] == "" and unknown["count"] == 1


def test_clients_in_english(valid_xml):
    add(valid_xml.replace("7654321CAM000", "7654312CAM000"), "F1")
    assert "control key" in client.get("/api/clients?lang=en").json()["clients"][0]["issues"][0]["message"]
