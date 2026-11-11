from teif_checker.rules import parties

from .conftest import run

ADDRESS = """          <PartnerAdresses lang="fr">
            <AdressDescription>45 avenue Habib Bourguiba, 3000 Sfax</AdressDescription>
            <Country codeList="ISO_3166-1">TN</Country>
          </PartnerAdresses>
"""


def test_reference_invoice(valid_xml):
    assert run(parties, valid_xml) == []


def test_partner_without_role(valid_xml):
    codes = run(parties, valid_xml.replace('<PartnerDetails functionCode="I-64">', "<PartnerDetails>"))
    assert "E_STRUCT_002" in codes and "W_PARTY_003" in codes


def test_no_seller(valid_xml):
    assert run(parties, valid_xml.replace('functionCode="I-62"', 'functionCode="I-67"')) == ["W_PARTY_001"]


def test_sender_differs_from_seller(valid_xml):
    xml = valid_xml.replace('<PartnerIdentifier type="I-01">1234567RAM000', '<PartnerIdentifier type="I-01">0736202XAM000')
    assert run(parties, xml) == ["W_PARTY_002"]


def test_customer_mentions(valid_xml):
    assert ADDRESS in valid_xml
    assert run(parties, valid_xml.replace(ADDRESS, "")) == ["W_PARTY_004"]
    assert run(parties, valid_xml.replace('functionCode="I-64"', 'functionCode="I-65"')) == ["W_PARTY_003"]


def test_structural_advice(valid_xml):
    assert run(parties, valid_xml.replace("FA-2026-00042", "FA/2026/00042")) == ["W_DOC_001"]
    start, end = valid_xml.index("        <Pyt>"), valid_xml.index("        <PytPai>")
    assert run(parties, valid_xml[:start] + valid_xml[end:]) == ["W_STRUCT_001"]


def test_missing_words_follow_the_language(valid_xml):
    from teif_checker.loader import load
    doc, _ = load(valid_xml.replace(ADDRESS, ""), lang="en")
    assert "address" in parties.check(doc)[0].message


def test_seller_and_customer_with_the_same_identifier(valid_xml):
    assert run(parties, valid_xml.replace("7654321CAM000", "1234567RAM000")) == ["W_PARTY_005"]
