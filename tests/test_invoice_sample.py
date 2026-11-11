from .webclient import client
from .workspace import workspace  # noqa: F401


def test_sample_set_covers_the_three_verdicts():
    body = client.post("/api/invoices/sample").json()
    assert body["count"] == 5 and len(body["imported"]) == 5
    assert sorted(i["status"] for i in body["imported"]) == ["compliant", "compliant", "rejected", "rejected", "review"]
    assert len({i["number"] for i in body["imported"]}) == 5


def test_sample_set_gives_the_audit_something_to_rank():
    client.post("/api/invoices/sample")
    ranking = client.get("/api/audit").json()["ranking"]
    assert ranking[0]["code"] == "E_XSD_005" and ranking[0]["files"] == 2
