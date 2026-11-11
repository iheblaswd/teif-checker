import re

from teif_checker.web.routes.pages import STATIC

from .webclient import client


def test_index_is_served():
    page = client.get("/")
    assert page.status_code == 200 and "teif-checker" in page.text


def test_every_static_file_is_served():
    files = [p.name for p in STATIC.iterdir() if p.is_file()]
    assert "index.html" in files
    for name in files:
        assert client.get(f"/static/{name}").status_code == 200, name


def test_index_only_references_files_that_exist():
    html = (STATIC / "index.html").read_text(encoding="utf-8")
    for name in re.findall(r'(?:src|href)="/static/([^"]+)"', html):
        assert (STATIC / name).is_file(), name


def test_scripts_never_build_markup_from_data():
    # Invoice content is untrusted: the page must only use textContent.
    for script in STATIC.glob("*.js"):
        assert "innerHTML" not in script.read_text(encoding="utf-8").replace("never innerHTML", ""), script.name
