"""Layer 1: turn raw bytes into a parsed document, or explain why not."""

from __future__ import annotations

import re
from pathlib import Path

from lxml import etree

from .model import ERROR, Document, Finding, RuleInfo, make_finding

LAYER = "xml"

RULES = {
    "E_XML_001": RuleInfo(
        ERROR, LAYER, "XML 1.0",
        fr="Le fichier n'est pas un XML bien formé : {detail}",
        en="The file is not well-formed XML: {detail}",
    ),
    "E_XML_002": RuleInfo(
        ERROR, LAYER, "XML 1.0",
        fr="Le fichier est vide.",
        en="The file is empty.",
    ),
    "E_XML_003": RuleInfo(
        ERROR, LAYER, "Signature Fournisseur V3.0 §8",
        fr="L'encodage déclaré est « {value} » : TTN exige UTF-8.",
        en='The declared encoding is "{value}": TTN requires UTF-8.',
    ),
}

_DECL = re.compile(rb"<\?xml[^>]*encoding\s*=\s*[\"']([^\"']+)[\"']", re.I)


def load(source: bytes | str | Path, lang: str = "fr") -> tuple[Document | None, list[Finding]]:
    """Parse ``source`` (bytes, XML text or a path).

    Returns ``(document, findings)``. The document is ``None`` when the file
    cannot be parsed at all, in which case nothing else can be checked.
    """
    if isinstance(source, Path):
        data = source.read_bytes()
    elif isinstance(source, str):
        data = source.encode("utf-8")
    else:
        data = source

    findings: list[Finding] = []
    if not data.strip():
        return None, [make_finding("E_XML_002", RULES["E_XML_002"], lang=lang)]

    declared = _DECL.search(data[:200])
    if declared and declared.group(1).decode("ascii", "replace").lower() not in ("utf-8", "utf8"):
        findings.append(
            make_finding("E_XML_003", RULES["E_XML_003"], lang=lang, line=1,
                         value=declared.group(1).decode("ascii", "replace"))
        )

    # No entity expansion, no network: an invoice is untrusted input.
    parser = etree.XMLParser(resolve_entities=False, no_network=True, huge_tree=False)
    try:
        root = etree.fromstring(data, parser)
    except etree.XMLSyntaxError as exc:
        findings.append(
            make_finding("E_XML_001", RULES["E_XML_001"], lang=lang,
                         line=exc.lineno, detail=str(exc.msg or exc))
        )
        return None, findings
    return Document(root.getroottree(), lang=lang), findings
