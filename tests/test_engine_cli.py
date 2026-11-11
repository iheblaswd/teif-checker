import json

from teif_checker import cli
from teif_checker.engine import catalogue, check
from teif_checker.report import render_text


def test_valid_invoice(valid_xml):
    result = check(valid_xml)
    assert result.valid and result.errors == []


def test_unparseable_file_stops_at_the_first_layer():
    result = check("<TEIF>")
    assert not result.valid and result.codes() == ["E_XML_001"]


def test_non_teif_document_only_gets_the_schema_verdict():
    assert check("<Invoice/>").codes() == ["E_XSD_001"]


def test_findings_are_ordered_by_line(valid_xml):
    xml = valid_xml.replace(">800.000<", ">800,000<").replace('code="I-11"', 'code="I-99"')
    lines = [f.line for f in check(xml).errors]
    assert lines == sorted(lines)


def test_catalogue_codes_are_well_formed():
    known = catalogue()
    assert known and all(code[:2] in ("E_", "W_", "I_") for code in known)
    assert all(info.fr and info.en and info.source for info in known.values())


def test_text_report(valid_xml):
    assert "Conforme" in render_text(check(valid_xml))
    assert "Not compliant" in render_text(check("<Invoice/>", lang="en"), "en")


def test_cli_exit_codes(tmp_path, valid_xml, capsys):
    good, bad = tmp_path / "good.xml", tmp_path / "bad.xml"
    good.write_text(valid_xml, encoding="utf-8")
    bad.write_text("<Invoice/>", encoding="utf-8")
    assert cli.main([str(good)]) == 0
    assert cli.main([str(bad)]) == 1
    assert cli.main([str(tmp_path / "missing.xml")]) == 2
    capsys.readouterr()
    cli.main([str(bad), "--json"])
    payload = json.loads(capsys.readouterr().out)
    assert payload[0]["valid"] is False and payload[0]["findings"][0]["code"] == "E_XSD_001"
