"""Payment code lists the schema types as free text, and Guide-only codes."""

from __future__ import annotations

from ..model import ERROR, WARNING, Document, Finding, RuleInfo
from ..referentials import GUIDE_ONLY_CODES, REFERENTIALS

LAYER = "business"

RULES = {
    "E_REF_001": RuleInfo(ERROR, LAYER, "Guide TEIF V2.0 §5.6.4.1.1, Annexe A (I-11)",
        fr="Conditions de paiement « {value} » inconnues. Codes admis : {allowed}.",
        en='Unknown payment terms "{value}". Allowed codes: {allowed}.'),
    "E_REF_002": RuleInfo(ERROR, LAYER, "Guide TEIF V2.0 §5.6.7.2, Annexe A (I-12)",
        fr="Condition de paiement « {value} » inconnue. Codes admis : {allowed}.",
        en='Unknown payment condition "{value}". Allowed codes: {allowed}.'),
    "E_REF_003": RuleInfo(ERROR, LAYER, "Guide TEIF V2.0 §5.6.7.3, Annexe A (I-13)",
        fr="Moyen de paiement « {value} » inconnu. Codes admis : {allowed}.",
        en='Unknown payment means "{value}". Allowed codes: {allowed}.'),
    "W_SPEC_001": RuleInfo(WARNING, LAYER, "Guide TEIF V2.0 Annexe A",
        fr="Le code « {value} » ({label}) est défini par le Guide mais absent du schéma TTN : "
           "il est officiel, pourtant la plateforme le rejettera.",
        en='Code "{value}" ({label}) is defined by the Guide but absent from the TTN schema: '
           "it is official, yet the platform will reject it."),
}

_CHECKS = (
    ("//PaymentTearmsTypeCode", "I-11", "E_REF_001"),
    ("//PaiConditionCode", "I-12", "E_REF_002"),
    ("//PaiMeansCode", "I-13", "E_REF_003"),
)
_CODE_ATTRIBUTES = ("functionCode", "code", "amountTypeCode", "refID", "type")


def check(doc: Document) -> list[Finding]:
    findings: list[Finding] = []
    for xpath, referential, code in _CHECKS:
        allowed = REFERENTIALS[referential]
        for node in doc.xpath(xpath):
            value = doc.text(node)
            if value not in allowed:
                findings.append(doc.finding(code, RULES[code], node, value=value,
                                            allowed=", ".join(allowed)))
    for node in doc.root.iter():
        if not isinstance(node.tag, str):
            continue
        for attribute in _CODE_ATTRIBUTES:
            value = node.get(attribute)
            if value in GUIDE_ONLY_CODES:
                findings.append(doc.finding("W_SPEC_001", RULES["W_SPEC_001"], node,
                                            value=value, label=GUIDE_ONLY_CODES[value]))
    return findings
