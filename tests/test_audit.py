from teif_checker import cli
from teif_checker.audit import audit, render_markdown


def write(folder, name, xml):
    path = folder / name
    path.write_text(xml, encoding="utf-8")
    return path


def test_audit_ranks_the_most_widespread_problem_first(tmp_path, valid_xml):
    comma = valid_xml.replace(">800.000<", ">800,000<")
    write(tmp_path, "a.xml", valid_xml)
    write(tmp_path, "b.xml", comma)
    write(tmp_path, "c.xml", comma.replace('code="I-11"', 'code="I-99"'))
    write(tmp_path, "d.xml", valid_xml.replace("FA-2026-00042", "FA/2026/00042"))
    report = audit([tmp_path])
    assert (len(report.clean), len(report.to_review), len(report.rejected)) == (1, 1, 2)
    assert report.ranking()[0] == ("E_XSD_005", 2)
    assert report.ranking()[-1] == ("W_DOC_001", 1)  # warnings after errors


def test_audit_report(tmp_path, valid_xml):
    write(tmp_path, "ok.xml", valid_xml)
    write(tmp_path, "ko.xml", valid_xml.replace(">800.000<", ">800,000<"))
    text = render_markdown(audit([tmp_path]))
    assert "À corriger en priorité" in text and "| ko.xml | rejeté | E_XSD_005 |" in text
    assert "point" in text  # the fix column comes from the explanations


def test_clean_folder(tmp_path, valid_xml):
    write(tmp_path, "ok.xml", valid_xml)
    assert "Aucun problème" in render_markdown(audit([tmp_path]))


def test_cli_audit_and_explain(tmp_path, valid_xml, capsys):
    write(tmp_path, "ko.xml", valid_xml.replace(">800.000<", ">800,000<"))
    out = tmp_path / "audit.md"
    assert cli.main([str(tmp_path), "--audit", "--out", str(out)]) == 1
    assert "Audit des factures TEIF" in out.read_text(encoding="utf-8")
    capsys.readouterr()
    cli.main([str(tmp_path / "ko.xml"), "--explain", "--lang", "en"])
    assert "How to fix" in capsys.readouterr().out


def test_cli_empty_folder(tmp_path):
    assert cli.main([str(tmp_path)]) == 2
