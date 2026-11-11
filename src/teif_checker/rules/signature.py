"""Structure of the supplier's XAdES-B signature.

Only the *structure* is checked: the right identifiers, algorithms and
references. Digests are not recomputed and the certificate chain is not
verified; TTN does both on receipt. A file can pass here and still carry a
cryptographically invalid signature. What this catches is the usual
integration mistakes: wrong algorithm, missing transform, wrong Id.
"""

from __future__ import annotations

from datetime import datetime

from ..model import ERROR, INFO, Document, Finding, RuleInfo

LAYER = "signature"
SPEC = "Spécifications Techniques de la Signature Fournisseur V3.0"

EXC_C14N = "http://www.w3.org/2001/10/xml-exc-c14n#"
RSA_SHA256 = "http://www.w3.org/2001/04/xmldsig-more#rsa-sha256"
SHA256 = "http://www.w3.org/2001/04/xmlenc#sha256"
XPATH_TRANSFORM = "http://www.w3.org/TR/1999/REC-xpath-19991116"

RULES = {
    "I_SIG_000": RuleInfo(INFO, LAYER, SPEC + " §2",
        fr="La facture n'est pas signée : elle devra l'être (XAdES-B, certificat TunTrust) "
           "avant l'envoi à TTN.",
        en="The invoice is not signed: it must be (XAdES-B, TunTrust certificate) before "
           "submission to TTN."),
    "E_SIG_001": RuleInfo(ERROR, LAYER, SPEC + " §2",
        fr="{count} signatures trouvées : une facture soumise en porte exactement une.",
        en="{count} signatures found: a submitted invoice carries exactly one."),
    "E_SIG_002": RuleInfo(ERROR, LAYER, SPEC + " §5.1",
        fr="L'identifiant de la signature est « {value} » : il doit être « SigFrs ».",
        en='The signature Id is "{value}": it must be "SigFrs".'),
    "E_SIG_003": RuleInfo(ERROR, LAYER, SPEC + " §5.2.1",
        fr="Canonicalisation « {value} » : la canonicalisation exclusive (xml-exc-c14n) est exigée.",
        en='Canonicalisation "{value}": exclusive canonicalisation (xml-exc-c14n) is required.'),
    "E_SIG_004": RuleInfo(ERROR, LAYER, SPEC + " §5.2.2",
        fr="Algorithme de signature « {value} » : RSA-SHA256 est exigé.",
        en='Signature algorithm "{value}": RSA-SHA256 is required.'),
    "E_SIG_005": RuleInfo(ERROR, LAYER, SPEC + " §5.2.3",
        fr="Algorithme d'empreinte « {value} » : SHA-256 est exigé.",
        en='Digest algorithm "{value}": SHA-256 is required.'),
    "E_SIG_006": RuleInfo(ERROR, LAYER, SPEC + " §5.2.3",
        fr="La référence « r-id-frs » est absente ou n'a pas ses trois transformations "
           "(deux filtres XPath puis la canonicalisation exclusive).",
        en='The "r-id-frs" reference is missing or lacks its three transforms '
           "(two XPath filters, then exclusive canonicalisation)."),
    "E_SIG_007": RuleInfo(ERROR, LAYER, SPEC + " §5.2.4",
        fr="La référence vers les propriétés signées (#xades-SigFrs) est absente.",
        en="The reference to the signed properties (#xades-SigFrs) is missing."),
    "E_SIG_008": RuleInfo(ERROR, LAYER, SPEC + " §5.4",
        fr="Le certificat du signataire est absent de ds:KeyInfo.",
        en="The signing certificate is missing from ds:KeyInfo."),
    "E_SIG_009": RuleInfo(ERROR, LAYER, SPEC + " §5.5.1",
        fr="La date de signature (xades:SigningTime) est absente ou illisible.",
        en="The signing time (xades:SigningTime) is missing or unreadable."),
}


def _valid_time(text: str) -> bool:
    try:
        datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return False
    return bool(text)


def check(doc: Document) -> list[Finding]:
    signatures = doc.xpath("/TEIF/ds:Signature")
    if not signatures:
        return [doc.finding("I_SIG_000", RULES["I_SIG_000"], doc.root)]

    findings: list[Finding] = []
    # TTN adds its own signature after validation; before that there is one.
    supplier = [s for s in signatures if s.get("Id") != "SigTTN"]
    if len(supplier) != 1:
        findings.append(doc.finding("E_SIG_001", RULES["E_SIG_001"], signatures[0], count=len(supplier)))
    sig = supplier[0] if supplier else signatures[0]

    def flag(code: str, node=None, **params) -> None:
        findings.append(doc.finding(code, RULES[code], node if node is not None else sig, **params))

    if sig.get("Id") != "SigFrs":
        flag("E_SIG_002", value=sig.get("Id", ""))

    c14n = doc.first("ds:SignedInfo/ds:CanonicalizationMethod", sig)
    if c14n is None or c14n.get("Algorithm") != EXC_C14N:
        flag("E_SIG_003", c14n, value=c14n.get("Algorithm", "") if c14n is not None else "")

    method = doc.first("ds:SignedInfo/ds:SignatureMethod", sig)
    if method is None or method.get("Algorithm") != RSA_SHA256:
        flag("E_SIG_004", method, value=method.get("Algorithm", "") if method is not None else "")

    for digest in doc.xpath("ds:SignedInfo/ds:Reference/ds:DigestMethod", sig):
        if digest.get("Algorithm") != SHA256:
            flag("E_SIG_005", digest, value=digest.get("Algorithm", ""))

    invoice_ref = doc.first("ds:SignedInfo/ds:Reference[@Id='r-id-frs']", sig)
    transforms = [t.get("Algorithm") for t in doc.xpath("ds:Transforms/ds:Transform", invoice_ref)] \
        if invoice_ref is not None else []
    if transforms != [XPATH_TRANSFORM, XPATH_TRANSFORM, EXC_C14N]:
        flag("E_SIG_006", invoice_ref)

    if doc.first("ds:SignedInfo/ds:Reference[@URI='#xades-SigFrs']", sig) is None:
        flag("E_SIG_007")

    certificate = doc.first("ds:KeyInfo/ds:X509Data/ds:X509Certificate", sig)
    if certificate is None or not doc.text(certificate):
        flag("E_SIG_008")

    signing_time = doc.first(".//xades:SignedProperties//xades:SigningTime", sig)
    if signing_time is None or not _valid_time(doc.text(signing_time)):
        flag("E_SIG_009", signing_time)
    return findings
