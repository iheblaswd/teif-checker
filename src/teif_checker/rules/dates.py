"""Dates: the schema types ``DateText`` as a plain string, so nothing checks it."""

from __future__ import annotations

from datetime import date, datetime

from ..model import ERROR, WARNING, Document, Finding, RuleInfo

LAYER = "business"
SOURCE = "Guide TEIF V2.0 §5.4.4 (Tableau 24)"

RULES = {
    "E_DATE_001": RuleInfo(ERROR, LAYER, SOURCE,
        fr="La date « {value} » ne respecte pas le format déclaré « {format} ».",
        en='Date "{value}" does not match its declared format "{format}".'),
    "E_DATE_002": RuleInfo(ERROR, LAYER, SOURCE,
        fr="« {value} » n'est pas une date réelle du calendrier.",
        en='"{value}" is not a real calendar date.'),
    "E_DATE_003": RuleInfo(ERROR, LAYER, SOURCE,
        fr="La période « {value} » se termine avant son début.",
        en='Period "{value}" ends before it starts.'),
    "W_DATE_004": RuleInfo(WARNING, LAYER, "cohérence des dates",
        fr="La date limite de paiement ({due}) précède la date d'émission ({issued}).",
        en="The payment due date ({due}) is before the issue date ({issued}).",
        inferred=True),
    "W_DATE_005": RuleInfo(WARNING, LAYER, "cohérence des dates",
        fr="La date d'émission ({issued}) est {problem} : le jour, le mois et l'année ont "
           "peut-être été inversés.",
        en="The issue date ({issued}) is {problem}: day, month and year may have been swapped.",
        inferred=True),
}

MAX_AGE_YEARS = 10

_LENGTH = {"ddMMyy": 6, "ddMMyyHHmm": 10}


def _parse(value: str, fmt: str) -> datetime | str:
    """Return the datetime, or the error code explaining why it cannot be read."""
    if len(value) != _LENGTH[fmt] or not value.isdigit():
        return "E_DATE_001"
    try:
        return datetime.strptime(value, "%d%m%y" if fmt == "ddMMyy" else "%d%m%y%H%M")
    except ValueError:
        return "E_DATE_002"


def check(doc: Document) -> list[Finding]:
    findings: list[Finding] = []
    header: dict[str, datetime] = {}
    for node in doc.xpath("//DateText"):
        fmt, value = node.get("format", ""), doc.text(node)
        if fmt in _LENGTH:
            parsed = _parse(value, fmt)
            if isinstance(parsed, str):
                findings.append(doc.finding(parsed, RULES[parsed], node, value=value, format=fmt))
            elif node.getparent().tag == "Dtm" and node.getparent().getparent().tag == "InvoiceBody":
                header[node.get("functionCode", "")] = parsed
        elif fmt == "ddMMyy-ddMMyy":
            parts = value.split("-")
            if len(parts) != 2:
                findings.append(doc.finding("E_DATE_001", RULES["E_DATE_001"], node, value=value, format=fmt))
                continue
            start, end = (_parse(part, "ddMMyy") for part in parts)
            failed = start if isinstance(start, str) else end if isinstance(end, str) else None
            if failed:
                findings.append(doc.finding(failed, RULES[failed], node, value=value, format=fmt))
            elif end < start:
                findings.append(doc.finding("E_DATE_003", RULES["E_DATE_003"], node, value=value))
    issued, due = header.get("I-31"), header.get("I-32")
    if issued and due and due.date() < issued.date():
        node = doc.first("/TEIF/InvoiceBody/Dtm/DateText[@functionCode='I-32']")
        findings.append(doc.finding("W_DATE_004", RULES["W_DATE_004"], node,
                                    due=due.strftime("%d/%m/%Y"), issued=issued.strftime("%d/%m/%Y")))
    if issued:
        today = date.today()
        problem = None
        if issued.date() > today:
            problem = {"fr": "dans le futur", "en": "in the future"}
        elif issued.year < today.year - MAX_AGE_YEARS:
            problem = {"fr": f"vieille de plus de {MAX_AGE_YEARS} ans",
                       "en": f"more than {MAX_AGE_YEARS} years old"}
        if problem:
            node = doc.first("/TEIF/InvoiceBody/Dtm/DateText[@functionCode='I-31']")
            findings.append(doc.finding("W_DATE_005", RULES["W_DATE_005"], node,
                                        issued=issued.strftime("%d/%m/%Y"),
                                        problem=problem.get(doc.lang, problem["fr"])))
    return findings
