"""Official TEIF code lists (Guide d'Implémentation TEIF V2.0, Annexe A).

Labels keep the Guide's own French wording so a code can be traced back to
its table.
"""

from __future__ import annotations

REFERENTIALS: dict[str, dict[str, str]] = {
    "I-0": {  # Partner identifier type
        "I-01": "Matricule Fiscal Tunisien",
        "I-02": "Carte d'identité nationale",
        "I-03": "Carte de séjour",
        "I-04": "Matricule Fiscal non tunisien",
    },
    "I-1": {  # Document type
        "I-11": "Facture",
        "I-12": "Facture d'avoir",
        "I-13": "Note d'honoraire",
        "I-14": "Décompte (marché public)",
        "I-15": "Facture Export",
        "I-16": "Bon de commande",
    },
    "I-3": {  # Date function
        "I-31": "Date d'émission du document",
        "I-32": "Date limite de paiement",
        "I-33": "Date de confirmation",
        "I-34": "Date d'expiration",
        "I-35": "Date du fichier joint",
        "I-36": "Période de facturation",
        "I-37": "Date de la génération de la référence",
        "I-38": "Autre",
    },
    "I-6": {  # Partner function
        "I-61": "Acheteur",
        "I-62": "Fournisseur",
        "I-63": "Vendeur",
        "I-64": "Client",
        "I-65": "Receveur de la facture",
        "I-66": "Emetteur de la facture",
        "I-67": "Exportateur",
        "I-68": "Importateur",
        "I-69": "Inspecteur",
    },
    "I-11": {  # Payment terms
        "I-111": "Basic",
        "I-112": "A une date fixe",
        "I-113": "Avec une période de grâce",
        "I-114": "Par virement bancaire",
        "I-115": "Exclusivement aux bureaux postaux",
        "I-116": "Autre",
        "I-117": "Par facilité",
    },
    "I-12": {  # Payment condition
        "I-121": "Paiement directe",
        "I-122": "A travers une institution financière spécifique",
        "I-123": "Quelle que soit la banque",
        "I-124": "Autre",
    },
    "I-13": {  # Payment means
        "I-131": "espèce",
        "I-132": "Chèque",
        "I-133": "Chèque certifié",
        "I-134": "Prélèvement bancaire",
        "I-135": "Virement bancaire",
        "I-136": "Swift",
        "I-137": "autre",
    },
    "I-16": {  # Tax type
        "I-161": "Droit de consommation",
        "I-162": "Taxe professionnelle de compétitivité FODEC",
        "I-163": "Taxe sur les emballages métalliques",
        "I-164": "Taxe pour la protection de l'environnement TPE",
        "I-165": "Taxe FODET (tourisme)",
        "I-166": "Taxe sur les climatiseurs",
        "I-167": "Taxes sur les lampes et les tubes",
        "I-168": "Taxes sur fruits et légumes (TFL) non soumis à la TVA",
        "I-169": "Taxes sur les produits de la pêche (non soumis à la TVA)",
        "I-160": "Taxes RB (non soumis à la TVA)",
        "I-1601": "Droit de timbre",
        "I-1602": "TVA",
        "I-1603": "Autre",
        "I-1604": "Retenue à la source",
    },
    "I-17": {  # Amount type
        "I-171": "Montant total HT de l'article",
        "I-172": "Montant total HT des articles",
        "I-173": "Montant payé",
        "I-174": "Montant HT de la charge/Service",
        "I-175": "Montant total HT des charges/Services",
        "I-176": "Montant total HT facture",
        "I-177": "Montant base taxe",
        "I-178": "Montant Taxe",
        "I-179": "Capital de l'entreprise",
        "I-180": "Montant Total TTC facture",
        "I-181": "Montant total Taxe",
        "I-182": "Montant total base taxe",
        "I-183": "Montant HT article unitaire",
        "I-184": "Montant total TTC des charges/Services",
        "I-185": "Montant total exonéré",
        "I-186": "Montant de crédit",
        "I-187": "Montant objet de suspension de la TVA",
        "I-188": "Montant net de l'article",
        "I-189": "Montant total HT toutes charges (services) comprises",
    },
}

# Codes the Guide defines but TTN's schema enumerations leave out.
GUIDE_ONLY_CODES = {
    "I-69": "Inspecteur",
    "I-818": "Numéro CNSS",
    "I-871": "Nom marché public",
    "I-1604": "Retenue à la source",
    "I-189": "Montant total HT toutes charges (services) comprises",
}


def label(code: str) -> str | None:
    for values in REFERENTIALS.values():
        if code in values:
            return values[code]
    return GUIDE_ONLY_CODES.get(code)


def codes(referential: str) -> list[str]:
    return list(REFERENTIALS.get(referential, {}))
