"""Who is invoicing whom, and structural advice the schema does not give."""

from __future__ import annotations

from ..model import ERROR, WARNING, Document, Finding, RuleInfo

LAYER = "business"
ART18 = "Code de la TVA, article 18 (mentions obligatoires)"

RULES = {
    "E_STRUCT_002": RuleInfo(ERROR, LAYER, "XSD TEIF 1.8.8 (functionCode use=required)",
        fr="Un partenaire (PartnerDetails) n'a pas d'attribut functionCode : son rôle est inconnu "
           "et son contenu échappe à tout contrôle.",
        en="A partner (PartnerDetails) has no functionCode attribute: its role is unknown and "
           "its content escapes validation."),
    "W_STRUCT_001": RuleInfo(WARNING, LAYER, "Guide TEIF V2.0, Tableau 4",
        fr="La section paiement ne contient aucun élément Pyt, que le Guide déclare obligatoire.",
        en="The payment section has no Pyt element, which the Guide marks mandatory."),
    "W_DOC_001": RuleInfo(WARNING, LAYER, "Spécifications FTP TTN v2.0 §4",
        fr="Le numéro de facture « {value} » contient « / », interdit dans le nom du fichier "
           "transmis à TTN.",
        en='Invoice number "{value}" contains "/", which the file name sent to TTN cannot.'),
    "W_PARTY_001": RuleInfo(WARNING, LAYER, ART18, inferred=True,
        fr="Aucun partenaire vendeur (I-62 Fournisseur, I-63 Vendeur ou I-66 Émetteur).",
        en="No selling partner (I-62 supplier, I-63 seller or I-66 issuer)."),
    "W_PARTY_002": RuleInfo(WARNING, LAYER, "cohérence émetteur / vendeur", inferred=True,
        fr="L'émetteur du message ({sender}) et le vendeur déclaré ({seller}) ont des "
           "identifiants différents.",
        en="The message sender ({sender}) and the declared seller ({seller}) have different "
           "identifiers."),
    "W_PARTY_003": RuleInfo(WARNING, LAYER, ART18, inferred=True,
        fr="Aucun partenaire acheteur (I-61 Acheteur ou I-64 Client) : l'identité du client est "
           "une mention obligatoire.",
        en="No buying partner (I-61 buyer or I-64 customer): the customer's identity is a "
           "mandatory mention."),
    "W_PARTY_004": RuleInfo(WARNING, LAYER, ART18, inferred=True,
        fr="Le client n'a pas de {missing} : c'est une mention obligatoire de la facture.",
        en="The customer has no {missing}: it is a mandatory mention of the invoice."),
    "W_PARTY_005": RuleInfo(WARNING, LAYER, "cohérence vendeur / client", inferred=True,
        fr="Le vendeur et le client ont le même identifiant ({value}) : une entreprise ne se "
           "facture pas à elle-même.",
        en="The seller and the customer have the same identifier ({value}): a company does not "
           "invoice itself."),
}

_SELLERS = ("I-62", "I-63", "I-66")
_BUYERS = ("I-61", "I-64")


def _partners(doc: Document, roles: tuple[str, ...]):
    return [p for p in doc.xpath("/TEIF/InvoiceBody/PartnerSection/PartnerDetails")
            if p.get("functionCode") in roles]


def check(doc: Document) -> list[Finding]:
    findings: list[Finding] = []
    lang = doc.lang if doc.lang in ("fr", "en") else "fr"

    for partner in doc.xpath("//PartnerDetails[not(@functionCode)]"):
        findings.append(doc.finding("E_STRUCT_002", RULES["E_STRUCT_002"], partner))

    for section in doc.xpath("//PytSectionDetails[not(Pyt)]"):
        findings.append(doc.finding("W_STRUCT_001", RULES["W_STRUCT_001"], section))

    number = doc.first("/TEIF/InvoiceBody/Bgm/DocumentIdentifier")
    if number is not None and "/" in doc.text(number):
        findings.append(doc.finding("W_DOC_001", RULES["W_DOC_001"], number, value=doc.text(number)))

    section = doc.first("/TEIF/InvoiceBody/PartnerSection")
    if section is None:
        return findings  # the schema layer already reports the missing section

    sellers = _partners(doc, _SELLERS)
    if not sellers:
        findings.append(doc.finding("W_PARTY_001", RULES["W_PARTY_001"], section))
    else:
        sender = doc.text(doc.first("/TEIF/InvoiceHeader/MessageSenderIdentifier"))
        identifiers = {doc.text(doc.first("Nad/PartnerIdentifier", s)) for s in sellers}
        if sender and sender not in identifiers:
            findings.append(doc.finding("W_PARTY_002", RULES["W_PARTY_002"], sellers[0],
                                        sender=sender, seller=", ".join(sorted(identifiers))))

    buyers = _partners(doc, _BUYERS)
    seller_ids = {doc.text(doc.first("Nad/PartnerIdentifier", s)) for s in sellers} - {""}
    for buyer in buyers:
        identifier = doc.text(doc.first("Nad/PartnerIdentifier", buyer))
        if identifier in seller_ids:
            findings.append(doc.finding("W_PARTY_005", RULES["W_PARTY_005"], buyer, value=identifier))
            break
    if not buyers:
        findings.append(doc.finding("W_PARTY_003", RULES["W_PARTY_003"], section))
    for buyer in buyers:
        if not doc.text(doc.first("Nad/PartnerName", buyer)):
            findings.append(doc.finding("W_PARTY_004", RULES["W_PARTY_004"], buyer,
                                        missing={"fr": "nom", "en": "name"}[lang]))
        if doc.first("Nad/PartnerAdresses", buyer) is None:
            findings.append(doc.finding("W_PARTY_004", RULES["W_PARTY_004"], buyer,
                                        missing={"fr": "adresse", "en": "address"}[lang]))
    return findings
