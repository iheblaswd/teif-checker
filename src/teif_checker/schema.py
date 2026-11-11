"""Layer 2: validation against TTN's official TEIF 1.8.8 schema (XSD 1.1)."""

from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

import xmlschema

from .model import DS_NS, ERROR, WARNING, Document, Finding, RuleInfo

LAYER = "xsd"
SOURCE = "XSD TEIF 1.8.8"
BUNDLED_VERSION = (1, 8, 8)
_DIR = Path(__file__).parent / "schemas"

RULES = {
    "E_XSD_001": RuleInfo(ERROR, LAYER, SOURCE,
        fr="La racine du document est <{value}> : une facture TEIF commence par <TEIF>.",
        en="The document root is <{value}>: a TEIF invoice starts with <TEIF>."),
    "E_XSD_002": RuleInfo(ERROR, LAYER, SOURCE,
        fr="L'attribut obligatoire « {attribute} » est absent.",
        en='The required attribute "{attribute}" is missing.'),
    "E_XSD_003": RuleInfo(ERROR, LAYER, SOURCE,
        fr="Élément mal placé ou non autorisé : {detail}",
        en="Element out of order or not allowed here: {detail}"),
    "E_XSD_004": RuleInfo(ERROR, LAYER, SOURCE + " / Guide TEIF V2.0 Annexe A",
        fr="La valeur « {value} » n'appartient pas à la liste autorisée : {allowed}.",
        en='The value "{value}" is not in the allowed list: {allowed}.'),
    "E_XSD_005": RuleInfo(ERROR, LAYER, SOURCE,
        fr="La valeur « {value} » n'a pas le format attendu ({detail}).",
        en='The value "{value}" does not have the expected format ({detail}).'),
    "E_XSD_006": RuleInfo(ERROR, LAYER, SOURCE,
        fr="La valeur est trop courte ou vide ({detail}).",
        en="The value is too short or empty ({detail})."),
    "E_XSD_007": RuleInfo(ERROR, LAYER, SOURCE,
        fr="La valeur est trop longue ({detail}).",
        en="The value is too long ({detail})."),
    "W_VER_001": RuleInfo(WARNING, LAYER, "version du schéma embarqué",
        fr="Le fichier déclare TEIF {value}, plus récent que le schéma {bundled} utilisé par cet "
           "outil : il a été contrôlé avec les règles {bundled}, le résultat peut donc différer "
           "de celui de TTN.",
        en="The file declares TEIF {value}, newer than the {bundled} schema this tool uses: it "
           "was checked with the {bundled} rules, so the result may differ from TTN's."),
    "E_XSD_008": RuleInfo(ERROR, LAYER, SOURCE,
        fr="Non-conformité au schéma : {detail}",
        en="Schema violation: {detail}"),
}

_ALLOWED = re.compile(r"must be one of (\[.*\])")
_ATTRIBUTE = re.compile(r"attribute '?([\w:-]+)'?")


@lru_cache(maxsize=2)
def _schema(signed: bool) -> xmlschema.XMLSchema11:
    name = "facture_INVOIC_V1.8.8_withSig.xsd" if signed else "facture_INVOIC_V1.8.8_withoutSig.xsd"
    # The signed schema imports xmldsig over HTTP; point it at the local copy
    # so validation never touches the network.
    return xmlschema.XMLSchema11(
        str(_DIR / name),
        locations={DS_NS: str(_DIR / "xmldsig-core-schema.xsd")},
    )


_AMOUNT_FORMAT = {"fr": "nombre avec un point décimal, sans espace ni virgule",
                  "en": "number with a decimal dot, no space or comma"}


def _classify(error: xmlschema.XMLSchemaValidationError, lang: str = "fr") -> tuple[str, dict[str, str]] | None:
    kind = type(error.validator).__name__
    reason = error.reason or ""
    if kind == "XsdAssert":
        return None  # identifier assertions are explained by the tax-identifier rule
    if "is not an element of the schema" in reason:
        return "E_XSD_001", {}
    if reason.startswith("missing required attribute"):
        found = _ATTRIBUTE.search(reason)
        return "E_XSD_002", {"attribute": found.group(1) if found else "?"}
    if kind == "XsdEnumerationFacets":
        allowed = _ALLOWED.search(reason)
        return "E_XSD_004", {"allowed": allowed.group(1) if allowed else reason}
    if kind == "XsdPatternFacets":
        if "[0-9]{1,15}" in reason:  # the amount pattern: say it in words
            return "E_XSD_005", {"detail": _AMOUNT_FORMAT.get(lang, _AMOUNT_FORMAT["fr"])}
        return "E_XSD_005", {"detail": reason}
    if kind == "XsdMinLengthFacet":
        return "E_XSD_006", {"detail": reason}
    if kind == "XsdMaxLengthFacet":
        return "E_XSD_007", {"detail": reason}
    if "Unexpected child" in reason or "not complete" in reason or "expected" in reason:
        return "E_XSD_003", {"detail": reason}
    return "E_XSD_008", {"detail": reason}


def declared_version(doc: Document) -> tuple[int, ...] | None:
    """The TEIF version the file declares, as a tuple, or None if unreadable."""
    value = doc.root.get("version", "")
    return tuple(int(part) for part in value.split(".")) if re.fullmatch(r"\d+(\.\d+){1,3}", value) else None


def newer_than_bundled(doc: Document) -> bool:
    version = declared_version(doc)
    return version is not None and version > BUNDLED_VERSION


def check(doc: Document) -> list[Finding]:
    findings: list[Finding] = []
    newer = newer_than_bundled(doc)
    if newer:
        # The schema we ship cannot judge a version it does not know. Saying
        # "TTN will reject this" would be false: report the limit instead.
        findings.append(doc.finding("W_VER_001", RULES["W_VER_001"], doc.root, value=doc.root.get("version"),
                                    bundled=".".join(map(str, BUNDLED_VERSION))))
    for error in _schema(doc.signed).iter_errors(doc.tree):
        if newer and error.path == "/TEIF" and "version=" in (error.reason or ""):
            continue
        classified = _classify(error, doc.lang)
        if classified is None:
            continue
        code, params = classified
        value = error.obj if isinstance(error.obj, str) else None
        if code == "E_XSD_001":
            value = doc.root.tag
        findings.append(
            doc.finding(code, RULES[code], path=error.path or "", line=error.sourceline,
                        value=value, **params)
        )
    return findings
