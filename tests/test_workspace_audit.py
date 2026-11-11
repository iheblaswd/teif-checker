from .webclient import client
from .workspace import workspace  # noqa: F401

COMMA = (">800.000<", ">800,000<")


def add(xml, number):
    client.post(f"/api/invoices?name={number}.xml", content=xml.replace("FA-2026-00042", number).encode())


def test_empty_workspace():
    assert client.get("/api/audit").json() == {"files": 0, "rejected": 0, "review": 0, "compliant": 0, "ranking": []}


def test_ranking_puts_errors_first_then_the_most_widespread(valid_xml):
    add(valid_xml, "F1")
    add(valid_xml.replace(*COMMA), "F2")
    add(valid_xml.replace(*COMMA).replace('code="I-11"', 'code="I-99"'), "F3")
    add(valid_xml.replace(">021226<", ">011026<"), "F4")
    body = client.get("/api/audit").json()
    assert (body["files"], body["rejected"], body["review"], body["compliant"]) == (4, 2, 1, 1)
    codes = [(p["code"], p["files"]) for p in body["ranking"]]
    assert codes[0] == ("E_XSD_005", 2) and codes[-1] == ("W_DATE_004", 1)
    top = body["ranking"][0]
    assert top["fix"] and {i["label"] for i in top["invoices"]} == {"F2", "F3"}


def test_a_problem_repeated_inside_one_invoice_counts_one_file(valid_xml):
    add(valid_xml.replace('lang="fr"', 'lang="tn"'), "F1")  # three occurrences in one file
    assert client.get("/api/audit").json()["ranking"][0]["files"] == 1


def test_audit_in_english(valid_xml):
    add(valid_xml.replace(*COMMA), "F1")
    assert "decimal dot" in client.get("/api/audit?lang=en").json()["ranking"][0]["message"]
