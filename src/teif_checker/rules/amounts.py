"""Numbers and amount coherence.

The Guide defines each amount type (Annexe A, I-17) but states no formula, so
the coherence checks below are *inferred*: they are warnings, never errors.
They are still worth having: the schema happily accepts a swapped tax base and
tax amount, and that swap is common because codes I-177 and I-178 are easy to
transpose.
"""

from __future__ import annotations

from decimal import Decimal, InvalidOperation

from ..model import ERROR, WARNING, Document, Finding, RuleInfo

LAYER = "business"
INFERRED = "déduit du Guide TEIF V2.0, Annexe A (I-17)"
TOLERANCE = Decimal("0.001")  # one millime

RULES = {
    "E_NUM_001": RuleInfo(ERROR, LAYER, "Guide TEIF V2.0 §5.10.1.2",
        fr="Le taux de taxe « {value} » n'est pas un nombre.",
        en='Tax rate "{value}" is not a number.'),
    "E_NUM_002": RuleInfo(ERROR, LAYER, "Guide TEIF V2.0 §5.8.1.9",
        fr="Le pourcentage « {value} » n'est pas un nombre.",
        en='Percentage "{value}" is not a number.'),
    "W_AMT_001": RuleInfo(WARNING, LAYER, INFERRED, inferred=True,
        fr="Total TTC {ttc} ≠ total HT {ht} + taxes {taxes} (= {expected}).",
        en="Total incl. tax {ttc} ≠ total excl. tax {ht} + taxes {taxes} (= {expected})."),
    "W_AMT_002": RuleInfo(WARNING, LAYER, INFERRED, inferred=True,
        fr="Taxe à {rate} % : montant {tax} ≠ base {base} × {rate} % (= {expected}).",
        en="Tax at {rate}%: amount {tax} ≠ base {base} × {rate}% (= {expected})."),
    "W_AMT_003": RuleInfo(WARNING, LAYER, INFERRED, inferred=True,
        fr="Total HT facture {ht} ≠ somme des lignes {lines}.",
        en="Invoice total excl. tax {ht} ≠ sum of the lines {lines}."),
    "W_AMT_004": RuleInfo(WARNING, LAYER, INFERRED, inferred=True,
        fr="Taxe à {rate} % : la base (I-177 = {base}) et le montant de taxe (I-178 = {tax}) "
           "semblent inversés.",
        en="Tax at {rate}%: the base (I-177 = {base}) and the tax amount (I-178 = {tax}) "
           "look swapped."),
}


def number(text: str) -> Decimal | None:
    try:
        value = Decimal(text.strip())
    except (InvalidOperation, AttributeError):
        return None
    return value if value.is_finite() else None


def amounts(doc: Document, node) -> dict[str, Decimal]:
    """Amounts under ``node`` keyed by their I-17 type code."""
    found: dict[str, Decimal] = {}
    for moa in doc.xpath(".//Moa", node):
        value = number(doc.text(doc.first("Amount", moa)))
        if value is not None:
            found[moa.get("amountTypeCode", "")] = value
    return found


def tax_details(doc: Document):
    """Yield (node, tax code, rate, amounts) for each invoice-level tax."""
    for detail in doc.xpath("/TEIF/InvoiceBody/InvoiceTax/InvoiceTaxDetails"):
        name = doc.first("Tax/TaxTypeName", detail)
        rate = number(doc.text(doc.first("Tax/TaxDetails/TaxRate", detail)))
        yield detail, (name.get("code", "") if name is not None else ""), rate, amounts(doc, detail)


def _close(a: Decimal, b: Decimal) -> bool:
    return abs(a - b) <= TOLERANCE


def _show(value: Decimal) -> str:
    return f"{value:.3f}"


def check(doc: Document) -> list[Finding]:
    findings: list[Finding] = []
    for node in doc.xpath("//TaxRate"):
        if number(doc.text(node)) is None:
            findings.append(doc.finding("E_NUM_001", RULES["E_NUM_001"], node, value=doc.text(node)))
    for node in doc.xpath("//Percentage"):
        if number(doc.text(node)) is None:
            findings.append(doc.finding("E_NUM_002", RULES["E_NUM_002"], node, value=doc.text(node)))

    total_tax = Decimal(0)
    reliable = True  # False as soon as a tax amount cannot be trusted
    for detail, _code, rate, found in tax_details(doc):
        base, tax = found.get("I-177"), found.get("I-178")
        if tax is None:
            reliable = False
            continue
        if base is not None and rate is not None and rate > 0:
            expected = base * rate / 100
            if not _close(tax, expected):
                reliable = False
                # A swap is recognised with a looser tolerance: the "base" was
                # itself rounded when it was computed as a tax amount.
                if abs(base - tax * rate / 100) <= Decimal("0.01"):
                    findings.append(doc.finding("W_AMT_004", RULES["W_AMT_004"], detail,
                                                rate=rate, base=_show(base), tax=_show(tax)))
                    tax = base  # use the real tax amount for the total below
                    reliable = True
                else:
                    findings.append(doc.finding("W_AMT_002", RULES["W_AMT_002"], detail, rate=rate,
                                                base=_show(base), tax=_show(tax), expected=_show(expected)))
        total_tax += tax

    invoice = doc.first("/TEIF/InvoiceBody/InvoiceMoa")
    totals = amounts(doc, invoice) if invoice is not None else {}
    ht, ttc = totals.get("I-176"), totals.get("I-180")
    if ht is not None and ttc is not None and reliable and not _close(ttc, ht + total_tax):
        findings.append(doc.finding("W_AMT_001", RULES["W_AMT_001"], invoice, ttc=_show(ttc),
                                    ht=_show(ht), taxes=_show(total_tax), expected=_show(ht + total_tax)))

    lines = [amounts(doc, lin).get("I-171") for lin in doc.xpath("/TEIF/InvoiceBody/LinSection/Lin")]
    if ht is not None and lines and all(value is not None for value in lines):
        total_lines = sum(lines, Decimal(0))
        if not _close(ht, total_lines):
            findings.append(doc.finding("W_AMT_003", RULES["W_AMT_003"], invoice,
                                        ht=_show(ht), lines=_show(total_lines)))
    return findings
