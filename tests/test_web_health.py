from .webclient import client


def test_health():
    body = client.get("/api/health").json()
    assert body["status"] == "ok" and body["version"]


def test_api_documentation_is_served():
    assert client.get("/api/docs").status_code == 200
