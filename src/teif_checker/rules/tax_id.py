"""Tax identifiers: matricule fiscal, CIN, carte de séjour.

The matricule fiscal has five parts (Guide TEIF V2.0 §5.2.1.1)::

    1427326 W A M 000
    |       | | | └ establishment number
    |       | | └ category code
    |       | └ VAT code
    |       └ control key
    └ 7-digit identifier

TTN's schema is narrower than the Guide on three parts, so an identifier can
be legitimate on paper and still be rejected by the platform. The schema is
what decides acceptance; the divergence is reported as a warning beside the
error so the rejection is understandable.
"""

from __future__ import annotations

import re

from ..model import ERROR, WARNING, Document, Finding, RuleInfo

LAYER = "business"
KEY_ALPHABET = "ABCDEFGHJKLMNPQRSTVWXYZ"  # 23 letters: no I, O, U

RULES = {
    "E_MF_001": RuleInfo(ERROR, LAYER, "XSD TEIF 1.8.8 (xs:assert) / Guide TEIF V2.0 §5.2.1.1",
        fr="L'identifiant « {value} » (type {type}) n'a pas le format exigé : {expected}.",
        en='Identifier "{value}" (type {type}) does not have the required format: {expected}.'),
    "W_MF_002": RuleInfo(WARNING, LAYER, "Guide TEIF V2.0 §5.2.1.1",
        fr="« {value} » est valide selon le Guide mais sera rejeté par le schéma TTN : {detail}.",
        en='"{value}" is valid per the Guide but will be rejected by the TTN schema: {detail}.'),
    "W_MF_003": RuleInfo(WARNING, LAYER, "clé de contrôle du matricule fiscal (modulo 23)",
        fr="La clé de contrôle de « {value} » devrait être « {expected} » et non « {found} » : "
           "le matricule contient probablement une faute de saisie ({places} emplacement(s) "
           "dans le fichier).",
        en='The control key of "{value}" should be "{expected}", not "{found}": '
           "the identifier probably contains a typo ({places} place(s) in the file).",
        inferred=True),
}

_MF_XSD = re.compile(r"[0-9]{7}[" + KEY_ALPHABET + r"][ABDNP][CMNP]000")
_MF_GUIDE = re.compile(r"[0-9]{7}[" + KEY_ALPHABET + r"][ABDFNP][CEMNP][0-9]{3}")
_EXPECTED = {
    "I-01": {"fr": "7 chiffres, clé, code TVA (A/B/D/N/P), catégorie (C/M/N/P), 000",
             "en": "7 digits, key, VAT code (A/B/D/N/P), category (C/M/N/P), 000"},
    "I-02": {"fr": "8 chiffres (CIN)", "en": "8 digits (national ID)"},
    "I-03": {"fr": "9 chiffres (carte de séjour)", "en": "9 digits (residence permit)"},
}


def control_key(digits: str) -> str:
    """Control letter of a 7-digit matricule: weighted sum (7..1) modulo 23."""
    total = sum(int(d) * (7 - i) for i, d in enumerate(digits))
    return KEY_ALPHABET[total % 23]


def _divergence(value: str, lang: str) -> str | None:
    """Why a Guide-valid matricule fails the schema, or None if it is simply wrong."""
    if not _MF_GUIDE.fullmatch(value):
        return None
    vat, category, establishment = value[8], value[9], value[10:]
    if establishment != "000" and category != "E":
        return None  # the Guide ties a secondary establishment to category E
    reasons = []
    if vat == "F":
        reasons.append({"fr": "code TVA F (forfaitaire) absent du schéma",
                        "en": "VAT code F (forfaitaire) is absent from the schema"}[lang])
    if category == "E":
        reasons.append({"fr": "catégorie E (établissement secondaire) absente du schéma",
                        "en": "category E (secondary establishment) is absent from the schema"}[lang])
    if establishment != "000":
        reasons.append({"fr": f"numéro d'établissement {establishment} (le schéma n'accepte que 000)",
                        "en": f"establishment number {establishment} (the schema only accepts 000)"}[lang])
    return ", ".join(reasons) or None


def _targets(doc: Document):
    """Identifiers the schema asserts on: sender, and the I-62 supplier partner."""
    yield from doc.xpath("/TEIF/InvoiceHeader/MessageSenderIdentifier")
    yield from doc.xpath("//PartnerDetails[@functionCode='I-62']/Nad/PartnerIdentifier")


def check(doc: Document) -> list[Finding]:
    findings: list[Finding] = []
    lang = doc.lang if doc.lang in ("fr", "en") else "fr"
    for node in _targets(doc):
        kind = node.get("type", "")
        value = node.text or ""
        if kind == "I-01":
            if not _MF_XSD.fullmatch(value):
                findings.append(doc.finding("E_MF_001", RULES["E_MF_001"], node, value=value,
                                            type=kind, expected=_EXPECTED[kind][lang]))
                detail = _divergence(value, lang)
                if detail:
                    findings.append(doc.finding("W_MF_002", RULES["W_MF_002"], node,
                                                value=value, detail=detail))
        elif kind == "I-02" and not re.fullmatch(r"[0-9]{8}", value):
            findings.append(doc.finding("E_MF_001", RULES["E_MF_001"], node, value=value,
                                        type=kind, expected=_EXPECTED[kind][lang]))
        elif kind == "I-03" and not re.fullmatch(r"[0-9]{9}", value):
            findings.append(doc.finding("E_MF_001", RULES["E_MF_001"], node, value=value,
                                        type=kind, expected=_EXPECTED[kind][lang]))

    # The control key is checked on every Tunisian matricule in the file,
    # including partners the schema does not look at. The same identifier
    # usually appears several times (header and partner section): it is one
    # mistake, so it is reported once, with the number of places.
    wrong: dict[str, list] = {}
    for node in doc.xpath("//*[@type='I-01'][self::MessageSenderIdentifier or "
                          "self::MessageRecieverIdentifier or self::PartnerIdentifier]"):
        value = (node.text or "").strip()
        if (re.fullmatch(r"[0-9]{7}[A-Z].*", value) and value[7] in KEY_ALPHABET
                and value[7] != control_key(value[:7])):
            wrong.setdefault(value, []).append(node)
    for value, nodes in wrong.items():
        findings.append(doc.finding("W_MF_003", RULES["W_MF_003"], nodes[0], value=value,
                                    expected=control_key(value[:7]), found=value[7],
                                    places=len(nodes)))
    return findings
