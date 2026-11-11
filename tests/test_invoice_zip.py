import io
import zipfile

from teif_checker.web import archive, store
from teif_checker.web.reporting import MAX_BYTES

from .webclient import client
from .workspace import workspace  # noqa: F401


def zipped(entries: dict) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as z:
        for name, content in entries.items():
            z.writestr(name, content)
    return buffer.getvalue()


def test_import_every_xml_of_an_archive(valid_xml):
    data = zipped({"nov/a.xml": valid_xml, "nov/b.XML": valid_xml.replace(">800.000<", ">800,000<"),
                   "nov/notes.txt": "hello", "empty.xml": "  "})
    response = client.post("/api/invoices/zip", content=data)
    assert response.status_code == 201
    body = response.json()
    assert [i["name"] for i in body["imported"]] == ["a.xml", "b.XML"]
    assert [i["status"] for i in body["imported"]] == ["compliant", "rejected"]
    assert {(s["name"], s["reason"]) for s in body["skipped"]} == {("notes.txt", "not_xml"), ("empty.xml", "empty")}
    assert store.counts()["all"] == 2


def test_entry_paths_are_never_used_as_paths(valid_xml, workspace):  # noqa: F811
    body = client.post("/api/invoices/zip", content=zipped({"../../evil.xml": valid_xml})).json()
    assert body["imported"][0]["name"] == "evil.xml"
    assert sorted(p.name for p in workspace.iterdir()) == ["workspace.db"]


def test_an_entry_that_expands_too_much_is_skipped():
    bomb = zipped({"big.xml": "<a>" + "x" * (MAX_BYTES + 10) + "</a>"})
    assert len(bomb) < MAX_BYTES // 10  # tiny on the wire
    body = client.post("/api/invoices/zip", content=bomb).json()
    assert body["imported"] == [] and body["skipped"] == [{"name": "big.xml", "reason": "too_large"}]


def test_too_many_entries(valid_xml, monkeypatch):
    monkeypatch.setattr(archive, "MAX_ENTRIES", 2)
    invoices, skipped = archive.read_invoices(zipped({f"{i}.xml": valid_xml for i in range(4)}))
    assert len(invoices) == 2 and [s["reason"] for s in skipped] == ["too_many", "too_many"]


def test_not_an_archive_and_oversized_archive():
    assert client.post("/api/invoices/zip", content=b"not a zip").status_code == 422
    assert client.post("/api/invoices/zip", content=b"x" * (archive.MAX_ARCHIVE_BYTES + 1)).status_code == 413
