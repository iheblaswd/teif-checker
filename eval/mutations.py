"""Seeded defects.

Each mutation takes a clean invoice and injects exactly one defect, together
with the code the checker is expected to raise. Broken invoices are derived,
never hand-written, so the corpus cannot drift from the reference files.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class Mutation:
    name: str
    expected: str  # code the checker must raise
    apply: Callable[[str], str]
    base: str = "valid-invoice.xml"
    description: str = ""


def swap(old: str, new: str, count: int = 1) -> Callable[[str], str]:
    def apply(xml: str) -> str:
        if old not in xml:
            raise ValueError(f"mutation target not found: {old!r}")
        return xml.replace(old, new, count)
    return apply


_TVA_BLOCK = (
    '<Moa currencyCodeList="ISO_4217" amountTypeCode="I-177">\n'
    '            <Amount currencyIdentifier="TND">1000.000</Amount>'
)
_STAMP = """      <InvoiceTaxDetails>
        <Tax>
          <TaxTypeName code="I-1601">Droit de timbre</TaxTypeName>
          <TaxDetails>
            <TaxRate>0</TaxRate>
          </TaxDetails>
        </Tax>
        <AmountDetails>
          <Moa currencyCodeList="ISO_4217" amountTypeCode="I-178">
            <Amount currencyIdentifier="TND">1.000</Amount>
          </Moa>
        </AmountDetails>
      </InvoiceTaxDetails>
"""
_SIGNED = "signed-invoice.xml"

MUTATIONS: list[Mutation] = [
    # --- file level -------------------------------------------------------
    Mutation("truncated-file", "E_XML_001", lambda x: x[: len(x) // 2],
             description="export interrupted half-way"),
    Mutation("empty-file", "E_XML_002", lambda x: "  \n"),
    Mutation("latin1-encoding", "E_XML_003", swap('encoding="UTF-8"', 'encoding="ISO-8859-1"')),
    # --- schema -----------------------------------------------------------
    Mutation("wrong-root", "E_XSD_001",
             lambda x: x.replace("<TEIF ", "<Invoice ").replace("</TEIF>", "</Invoice>"),
             description="a non-TEIF document"),
    Mutation("newer-teif-version", "W_VER_001", swap('version="1.8.8"', 'version="1.8.9"'),
             description="a version the bundled schema does not know: a warning, not a rejection"),
    Mutation("missing-version", "E_XSD_002", swap(' version="1.8.8"', "")),
    Mutation("missing-invoice-number-element", "E_XSD_003",
             swap("<DocumentIdentifier>FA-2026-00042</DocumentIdentifier>\n", "")),
    Mutation("unknown-document-type", "E_XSD_004", swap('code="I-11"', 'code="I-99"')),
    Mutation("unknown-language", "E_XSD_004", swap('lang="fr"', 'lang="tn"')),
    Mutation("amount-with-comma", "E_XSD_005", swap(">800.000<", ">800,000<"),
             description="decimal comma instead of a dot"),
    Mutation("amount-with-thousands-space", "E_XSD_005", swap(">1191.000<", ">1 191.000<")),
    Mutation("empty-invoice-number", "E_XSD_006", swap(">FA-2026-00042<", "><")),
    Mutation("invoice-number-too-long", "E_XSD_007", swap("FA-2026-00042", "FA-" + "9" * 80)),
    # --- tax identifiers --------------------------------------------------
    Mutation("mf-with-slashes", "E_MF_001", swap("1234567RAM000", "1234567R/A/M/000", 2),
             description="matricule copied with its slashes"),
    Mutation("mf-too-short", "E_MF_001", swap("1234567RAM000", "123456RAM000", 2)),
    Mutation("mf-forbidden-key-letter", "E_MF_001", swap("1234567RAM000", "1234567OAM000", 2)),
    Mutation("mf-forfaitaire", "W_MF_002", swap("1234567RAM000", "1234567RFM000", 2),
             description="legitimate per the Guide, rejected by the schema"),
    Mutation("mf-secondary-establishment", "W_MF_002", swap("1234567RAM000", "1234567RAE001", 2)),
    Mutation("mf-typo-in-digits", "W_MF_003", swap("7654321CAM000", "7654312CAM000", 2),
             description="two digits swapped in the customer's matricule"),
    # --- code lists -------------------------------------------------------
    Mutation("unknown-payment-terms", "E_REF_001", swap(">I-114<", ">VIREMENT<")),
    Mutation("unknown-payment-condition", "E_REF_002", swap(">I-121<", ">I-129<")),
    Mutation("unknown-payment-means", "E_REF_003", swap(">I-135<", ">CHQ<")),
    Mutation("withholding-tax-code", "W_SPEC_001", swap('code="I-1601"', 'code="I-1604"')),
    # --- dates ------------------------------------------------------------
    Mutation("date-iso-format", "E_DATE_001", swap(">021126<", ">2026-11-02<")),
    Mutation("date-month-13", "E_DATE_002", swap(">021126<", ">021326<")),
    Mutation("date-year-first", "W_DATE_005", swap(">021126<", ">261102<"),
             description="yyMMdd instead of ddMMyy: still a real date, but in 2002"),
    Mutation("period-reversed", "E_DATE_003",
             swap('<DateText functionCode="I-32" format="ddMMyy">021226</DateText>',
                  '<DateText functionCode="I-36" format="ddMMyy-ddMMyy">301126-011126</DateText>')),
    Mutation("due-before-issue", "W_DATE_004", swap(">021226<", ">011026<")),
    # --- numbers and amounts ----------------------------------------------
    Mutation("rate-with-percent-sign", "E_NUM_001", swap("<TaxRate>19</TaxRate>", "<TaxRate>19%</TaxRate>")),
    Mutation("wrong-total-ttc", "W_AMT_001", swap(">1191.000<", ">1190.000<"),
             description="stamp duty left out of the total"),
    Mutation("wrong-vat-amount", "W_AMT_002", swap(">190.000<", ">180.000<")),
    Mutation("lines-do-not-add-up", "W_AMT_003", swap(">800.000<", ">700.000<")),
    Mutation("base-and-tax-swapped", "W_AMT_004",
             lambda x: x.replace(_TVA_BLOCK, _TVA_BLOCK.replace("I-177", "I-17X"))
                        .replace('amountTypeCode="I-178">\n            <Amount currencyIdentifier="TND">190.000',
                                 'amountTypeCode="I-177">\n            <Amount currencyIdentifier="TND">190.000')
                        .replace("I-17X", "I-178"),
             description="I-177 and I-178 transposed"),
    # --- Tunisian tax -----------------------------------------------------
    Mutation("abolished-vat-rate", "W_FISC_001",
             lambda x: x.replace("<TaxRate>19</TaxRate>", "<TaxRate>18</TaxRate>").replace(">190.000<", ">180.000<")
                        .replace(">1191.000<", ">1181.000<"),
             description="18% rate abolished in 2018, amounts otherwise coherent"),
    Mutation("missing-stamp-duty", "W_FISC_002",
             lambda x: x.replace(_STAMP, "").replace(">1191.000<", ">1190.000<")),
    Mutation("old-stamp-duty-amount", "W_FISC_003",
             lambda x: x.replace(">1.000</Amount>", ">0.600</Amount>").replace(">1191.000<", ">1190.600<")),
    # --- parties ----------------------------------------------------------
    Mutation("partner-without-role", "E_STRUCT_002", swap('<PartnerDetails functionCode="I-64">', "<PartnerDetails>")),
    Mutation("invoice-number-with-slash", "W_DOC_001", swap("FA-2026-00042", "FA/2026/00042")),
    Mutation("no-payment-terms", "W_STRUCT_001",
             swap("""        <Pyt>
          <PaymentTearmsTypeCode>I-114</PaymentTearmsTypeCode>
          <PaymentTearmsDescription>Paiement a 30 jours par virement</PaymentTearmsDescription>
        </Pyt>
""", "")),
    Mutation("seller-differs-from-sender", "W_PARTY_002",
             swap('<PartnerIdentifier type="I-01">1234567RAM000', '<PartnerIdentifier type="I-01">7654321CAM000')),
    Mutation("customer-is-the-seller", "W_PARTY_005", swap("7654321CAM000", "1234567RAM000", 2),
             description="customer record created with the seller's own matricule"),
    Mutation("no-customer", "W_PARTY_003", swap('functionCode="I-64"', 'functionCode="I-65"')),
    Mutation("customer-without-address", "W_PARTY_004",
             swap("""          <PartnerAdresses lang="fr">
            <AdressDescription>45 avenue Habib Bourguiba, 3000 Sfax</AdressDescription>
            <Country codeList="ISO_3166-1">TN</Country>
          </PartnerAdresses>
""", "")),
    # --- signature --------------------------------------------------------
    Mutation("signature-wrong-id", "E_SIG_002", swap('Id="SigFrs"', 'Id="Signature1"'), base=_SIGNED),
    Mutation("signature-inclusive-c14n", "E_SIG_003",
             swap('<ds:CanonicalizationMethod Algorithm="http://www.w3.org/2001/10/xml-exc-c14n#"/>',
                  '<ds:CanonicalizationMethod Algorithm="http://www.w3.org/TR/2001/REC-xml-c14n-20010315"/>'),
             base=_SIGNED),
    Mutation("signature-sha1", "E_SIG_004", swap("xmldsig-more#rsa-sha256", "xmldsig#rsa-sha1"), base=_SIGNED),
    Mutation("digest-sha1", "E_SIG_005", swap("xmlenc#sha256", "xmldsig#sha1"), base=_SIGNED),
    Mutation("signature-missing-transform", "E_SIG_006",
             swap("""          <ds:Transform Algorithm="http://www.w3.org/TR/1999/REC-xpath-19991116">
            <ds:XPath>not(ancestor-or-self::RefTtnVal)</ds:XPath>
          </ds:Transform>
""", ""), base=_SIGNED),
    Mutation("signature-no-signed-properties-ref", "E_SIG_007", swap('URI="#xades-SigFrs"', 'URI="#other"'), base=_SIGNED),
    Mutation("signature-no-certificate", "E_SIG_008",
             swap("<ds:X509Certificate>RkFLRS1DRVJUSUZJQ0FURS1GT1ItVEVTVFMtT05MWQ==</ds:X509Certificate>",
                  "<ds:X509SubjectName>CN=nobody</ds:X509SubjectName>"), base=_SIGNED),
    Mutation("signature-bad-signing-time", "E_SIG_009", swap("2026-11-02T10:15:00Z", "02/11/2026"), base=_SIGNED),
]
