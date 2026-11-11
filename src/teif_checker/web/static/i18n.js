// Interface strings. French is the default; other languages register
// themselves on TEIF.strings (see i18n-en.js).
window.TEIF = window.TEIF || {};
TEIF.strings = {
  fr: {
    language: "Langue",
    chooseFile: "Choisir une facture",
    trySample: "Essayer l'exemple",
    welcomeTitle: "Contrôlez une facture électronique tunisienne",
    welcomeText: "Déposez ici un fichier TEIF (XML), ou choisissez-le. Le contrôle est fait par le moteur ; l'agent explique ensuite le résultat.",
    agentTitle: "Demander à l'agent",
    agentIdle: "Chargez une facture pour poser vos questions.",
    agentAll: "Il répond à partir du rapport. Sélectionnez un problème pour une question précise.",
    agentSelected: "Il répond à propos du problème sélectionné.",
    yourQuestion: "Votre question",
    askPlaceholder: "Posez une question sur cette facture",
    send: "Envoyer",
    checking: "Contrôle en cours…",
    thinking: "L'agent réfléchit…",
    tooLarge: "Fichier trop volumineux (2 Mo maximum).",
    failed: "Le contrôle a échoué. Vérifiez que le serveur est démarré.",
    askFailed: "L'agent n'a pas pu répondre. Réessayez.",
    reportTitle: "Rapport de conformité",
    compliant: "Conforme",
    toReview: "Conforme, à vérifier",
    notCompliant: "Non conforme",
    errors: "erreur(s) bloquante(s)",
    warnings: "point(s) à vérifier",
    signed: "Signée",
    unsigned: "Non signée",
    signedHint: "structure de signature présente",
    unsignedHint: "à signer avant l'envoi",
    severity: { error: "Bloquant", warning: "À vérifier", info: "Information" },
    line: "ligne",
    times: "fois",
    fix: "Correction : ",
    inferred: "Contrôle de cohérence déduit des définitions officielles : aucun texte ne l'impose.",
    nothing: "Aucun problème détecté : TTN devrait accepter ce fichier.",
    modeAi: "Réponses rédigées par l'agent IA à partir du rapport du moteur. Le contenu de la facture lui est transmis.",
    modeOffline: "Agent IA non configuré : les réponses viennent du catalogue d'explications.",
    suggestAll: ["Pourquoi TTN rejetterait cette facture ?", "Par quoi dois-je commencer ?", "Que dois-je demander à l'éditeur de mon logiciel ?"],
    suggestSelected: ["Comment je corrige ça dans mon logiciel ?", "Est-ce grave si je l'envoie comme ça ?", "Est-ce que ça touchera mes prochaines factures ?"],
  },
};
TEIF.lang = "fr";
TEIF.t = function (key) {
  const table = TEIF.strings[TEIF.lang] || TEIF.strings.fr;
  return key in table ? table[key] : TEIF.strings.fr[key];
};
