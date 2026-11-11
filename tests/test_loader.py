from teif_checker.loader import load


def test_well_formed_document_loads():
    doc, findings = load('<?xml version="1.0" encoding="UTF-8"?><TEIF/>')
    assert doc is not None and findings == []


def test_empty_input():
    doc, findings = load(b"   \n")
    assert doc is None and [f.code for f in findings] == ["E_XML_002"]


def test_malformed_xml_reports_the_line():
    doc, findings = load("<TEIF>\n<InvoiceHeader>\n</TEIF>")
    assert doc is None
    assert findings[0].code == "E_XML_001" and findings[0].line == 3


def test_non_utf8_encoding_is_reported_but_still_parsed():
    doc, findings = load('<?xml version="1.0" encoding="ISO-8859-1"?><TEIF/>'.encode("latin-1"))
    assert doc is not None
    assert [f.code for f in findings] == ["E_XML_003"] and findings[0].value == "ISO-8859-1"


def test_messages_follow_the_language():
    assert "vide" in load(b"", lang="fr")[1][0].message
    assert "empty" in load(b"", lang="en")[1][0].message


def test_entities_are_not_expanded():
    xml = '<!DOCTYPE t [<!ENTITY x SYSTEM "file:///etc/passwd">]><TEIF>&x;</TEIF>'
    doc, _ = load(xml)
    assert doc is not None and "root:" not in (doc.root.text or "")
