// Interface strings. French is the default; other languages register
// themselves on TEIF.strings (see i18n-en.js).
window.TEIF = window.TEIF || {};
TEIF.strings = {
  fr: {
    language: "Langue",
    navInvoices: "Factures",
    navAudit: "Audit",
    navClients: "Clients",
    storageNote: "Les factures importées restent sur cet ordinateur.",
    listEmpty: "Aucune facture pour l'instant. Importez un fichier TEIF (XML) ou une archive ZIP, ou déposez-les ici.",
    detailEmpty: "Sélectionnez une facture pour voir son contrôle.",
    importFiles: "Importer",
    importing: "Import en cours…",
    imported: "{n} facture(s) importée(s)",
    skipped: "{n} fichier(s) ignoré(s) : {names}",
    importFailed: "L'import a échoué : {name}",
    tooLarge: "fichier trop volumineux",
    notZip: "archive illisible",
    filterAll: "Toutes",
    status: { rejected: "Rejetée", review: "À vérifier", compliant: "Conforme" },
    filter: { rejected: "Rejetées", review: "À vérifier", compliant: "Conformes" },
    noNumber: "Sans numéro",
    journey: { generated: "Générée", checked: "Contrôlée", signed: "Signée", filed: "Déposée chez TTN" },
    blocked: "Contrôle : {n} blocage(s)",
    severity: { error: "Bloquant", warning: "À vérifier", info: "Information" },
    line: "ligne",
    times: "fois",
    fix: "Correction : ",
    inferred: "Contrôle de cohérence déduit des définitions officielles : aucun texte ne l'impose.",
    nothing: "Aucun problème détecté : TTN devrait accepter ce fichier.",
    assistant: "Assistant",
    assistantAll: "Il répond à partir du contrôle de cette facture. Sélectionnez un problème pour une question précise.",
    assistantSelected: "Il répond à propos du problème sélectionné.",
    yourQuestion: "Votre question",
    askPlaceholder: "Posez une question sur cette facture",
    send: "Envoyer",
    thinking: "L'assistant réfléchit…",
    askFailed: "L'assistant n'a pas pu répondre. Réessayez.",
    modeAi: "Assistant IA actif : le contrôle et un extrait de la facture lui sont transmis.",
    modeOffline: "Assistant IA non configuré : réponses tirées du catalogue d'explications.",
    suggestAll: ["Pourquoi TTN rejetterait cette facture ?", "Par quoi dois-je commencer ?"],
    suggestSelected: ["Comment je corrige ça dans mon logiciel ?", "Est-ce grave si je l'envoie comme ça ?"],
    remove: "Supprimer cette facture",
    removeConfirm: "Confirmer la suppression",
    cancel: "Annuler",
    auditTitle: "Audit de toutes les factures",
    auditLead: "Ce qu'il faut corriger en premier, classé par nombre de factures touchées.",
    auditEmpty: "Importez des factures pour lancer l'audit.",
    auditClean: "Aucun problème sur les factures importées.",
    kpi: { files: "factures contrôlées", compliant: "conformes", review: "à vérifier", rejected: "rejetées par TTN" },
    colProblem: "Problème",
    colInvoices: "Factures",
    colFix: "Correction",
    more: "et {n} autre(s)",
    clientsTitle: "Clients",
    clientsLead: "Les clients de vos factures importées. Les fiches à corriger sont en premier.",
    clientsEmpty: "Importez des factures pour voir vos clients.",
    clientsToFix: "{n} fiche(s) client à corriger",
    clientsAllGood: "Aucune fiche client à corriger.",
    unknownClient: "Client non identifié",
    noIdentifier: "Sans matricule",
    colClient: "Client",
    colTotal: "Montant facturé",
    colRecord: "Fiche client",
    recordOk: "Rien à corriger",
  },
};
TEIF.lang = "fr";
TEIF.t = function (key, values) {
  const table = TEIF.strings[TEIF.lang] || TEIF.strings.fr;
  let text = key in table ? table[key] : TEIF.strings.fr[key];
  if (values && typeof text === "string") {
    Object.keys(values).forEach((name) => { text = text.replace("{" + name + "}", values[name]); });
  }
  return text;
};
