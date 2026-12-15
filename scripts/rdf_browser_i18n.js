/* BodyWeb RDF Browser translations. Presentation only: Turtle data and RDF IRIs are unchanged. */
(() => {
  "use strict";
  const UI = {
    en: {
      navOntology: "Ontology", navExternal: "Reused vocabularies", externalHeading: "Reused external terms", externalIntro: "Open a term to see its actual ontology references and warehouse uses, or follow its canonical IRI. No external ontology is copied or redefined.", externalOrigin: "Vocabulary", navDataset: "Warehouse dataset", navSource: "Source on GitHub",
      language: "Language", back: "← All resources", sourceLabel: "Source",
      outgoing: "Outgoing statements", incoming: "Incoming statements",
      predicate: "Predicate", object: "Object", subject: "Subject",
      noIncoming: "No incoming statements in these local files.",
      heading: "Browse BodyWeb RDF as Linked Data",
      introduction: "Choose a resource below to inspect its RDF statements. Every local resource is a hyperlink: follow <code>bw:hasBody</code>, <code>bw:hasAbility</code>, <code>bw:signifies</code>, and other relations. The source Turtle files are not changed.",
      resourcePages: "resource pages", distinctStatements: "distinct RDF statements",
      filter: "Filter resources", filterPlaceholder: "e.g. charlie, Body, Signifier",
      ontology: "Ontology", dataset: "Warehouse dataset", resource: "Resource", rdfType: "RDF type",
      externalNote: "External term pages summarize local references and link to their original IRIs. The source graphs are unchanged.",
      translationNote: "Only display text is translated; RDF IRIs, types, and original language tags remain unchanged.",
      navConnections: "Connections",
      connectionsHeading: "How BodyWeb connects to other vocabularies",
      connectionsIntro: "These are asserted ontology links. An OWL union is an alternative, not two independent domain or range assertions. References and imports are distinguished by their RDF predicates.",
      ontologyUsage: "Ontology connections",
      datasetUsage: "Warehouse examples",
      externalPageIntro: "This page shows how this external term is used in the local RDF. It is not a declaration of the external ontology.",
      canonical: "Open canonical IRI ↗",
      notDeclared: "No local definition is asserted for this term.",
      noUsage: "No references in this source."
    },
    pt: {
      navOntology: "Ontologia", navExternal: "Vocabulários reutilizados", externalHeading: "Termos externos reutilizados", externalIntro: "Abra um termo para consultar seus vínculos na ontologia e usos no depósito, ou acesse seu IRI canônico. Nenhuma ontologia externa é copiada ou redefinida.", externalOrigin: "Vocabulário", navDataset: "Dataset do depósito", navSource: "Código no GitHub",
      language: "Idioma", back: "← Todos os recursos", sourceLabel: "Fonte",
      outgoing: "Triplas de saída", incoming: "Triplas de entrada",
      predicate: "Predicado", object: "Objeto", subject: "Sujeito",
      noIncoming: "Nenhuma tripla de entrada nestes arquivos.",
      heading: "Navegar pela BodyWeb como Dados Ligados",
      introduction: "Selecione um recurso para examinar suas triplas RDF. Cada recurso local é um hiperlink: siga <code>bw:hasBody</code>, <code>bw:hasAbility</code>, <code>bw:signifies</code> e outras relações. Os arquivos Turtle originais não são alterados.",
      resourcePages: "páginas de recursos", distinctStatements: "triplas RDF distintas",
      filter: "Filtrar recursos", filterPlaceholder: "ex.: charlie, Body, Signifier",
      ontology: "Ontologia", dataset: "Dataset do depósito", resource: "Recurso", rdfType: "Tipo RDF",
      externalNote: "As páginas de termos externos resumem referências locais e apontam para seus IRIs originais. Os grafos de origem não mudam.",
      translationNote: "Somente a apresentação é traduzida; os IRIs, tipos e marcadores de idioma originais do RDF não mudam.",
      navConnections: "Conexões",
      connectionsHeading: "Como a BodyWeb se conecta a outros vocabulários",
      connectionsIntro: "Estes vínculos são declarados na ontologia. Uma união OWL representa alternativas, não duas declarações independentes de domínio ou alcance. Os predicados RDF distinguem referências de importações.",
      ontologyUsage: "Conexões na ontologia",
      datasetUsage: "Exemplos do depósito",
      externalPageIntro: "Esta página mostra como o termo externo é utilizado no RDF local. Ela não declara novamente a ontologia externa.",
      canonical: "Abrir IRI canônico ↗",
      notDeclared: "Não há definição local declarada para este termo.",
      noUsage: "Nenhuma referência nesta fonte."
    },
    fr: {
      navOntology: "Ontologie", navExternal: "Vocabulaires réutilisés", externalHeading: "Termes externes réutilisés", externalIntro: "Ouvrez un terme pour voir ses liens dans l’ontologie et ses usages dans l’entrepôt, ou suivez son IRI canonique. Aucune ontologie externe n’est copiée ni redéfinie.", externalOrigin: "Vocabulaire", navDataset: "Jeu de données de l’entrepôt", navSource: "Code sur GitHub",
      language: "Langue", back: "← Toutes les ressources", sourceLabel: "Source",
      outgoing: "Triplets sortants", incoming: "Triplets entrants",
      predicate: "Prédicat", object: "Objet", subject: "Sujet",
      noIncoming: "Aucun triplet entrant dans ces fichiers.",
      heading: "Parcourir BodyWeb comme des données liées",
      introduction: "Choisissez une ressource pour consulter ses triplets RDF. Chaque ressource locale est un hyperlien : suivez <code>bw:hasBody</code>, <code>bw:hasAbility</code>, <code>bw:signifies</code> et les autres relations. Les fichiers Turtle d’origine ne sont pas modifiés.",
      resourcePages: "pages de ressources", distinctStatements: "triplets RDF distincts",
      filter: "Filtrer les ressources", filterPlaceholder: "ex. : charlie, Body, Signifier",
      ontology: "Ontologie", dataset: "Jeu de données de l’entrepôt", resource: "Ressource", rdfType: "Type RDF",
      externalNote: "Les pages de termes externes résument les références locales et renvoient à leurs IRI d’origine. Les graphes sources restent inchangés.",
      translationNote: "Seul le texte affiché est traduit ; les IRI, les types et les étiquettes de langue RDF d’origine ne changent pas.",
      navConnections: "Connexions",
      connectionsHeading: "Comment BodyWeb se connecte aux autres vocabulaires",
      connectionsIntro: "Ces liens sont déclarés dans l’ontologie. Une union OWL représente des alternatives, pas deux déclarations indépendantes de domaine ou de portée. Les prédicats RDF distinguent les références des imports.",
      ontologyUsage: "Connexions dans l’ontologie",
      datasetUsage: "Exemples de l’entrepôt",
      externalPageIntro: "Cette page montre comment ce terme externe est utilisé dans le RDF local. Elle ne redéfinit pas l’ontologie externe.",
      canonical: "Ouvrir l’IRI canonique ↗",
      notDeclared: "Aucune définition locale n’est déclarée pour ce terme.",
      noUsage: "Aucune référence dans cette source."
    }
  };

  /* Each key is the source English literal (whitespace-normalized). */
  const RDF_TEXT = {
    "BodyWeb Ontology": {
      pt: "Ontologia BodyWeb",
      fr: "Ontologie BodyWeb"
    },
    "An ontology for representing the embodiment of autonomous agents on the Web, supporting the manifestation of bodily abilities, interaction possibilities, autonomy and cooperation.": {
      pt: "Uma ontologia para representar a corporeidade de agentes autônomos na Web, incluindo a manifestação de habilidades corporais, possibilidades de interação, autonomia e cooperação.",
      fr: "Une ontologie pour représenter l’incarnation des agents autonomes sur le Web, notamment leurs capacités corporelles, les possibilités d’interaction, l’autonomie et la coopération."
    },
    "Body": {pt:"Corpo",fr:"Corps"},
    "An entity through which an agent manifests its characteristics, abilities and interaction possibilities on the Web.": {
      pt:"Uma entidade por meio da qual um agente manifesta suas características, habilidades e possibilidades de interação na Web.",
      fr:"Une entité par laquelle un agent manifeste ses caractéristiques, ses capacités et ses possibilités d’interaction sur le Web."
    },
    "Ability": {pt:"Habilidade",fr:"Capacité"},
    "An ability that enables an agent to perform a behavior through its body.": {
      pt:"Uma habilidade que permite a um agente realizar um comportamento por meio de seu corpo.",
      fr:"Une capacité permettant à un agent d’effectuer un comportement par l’intermédiaire de son corps."
    },
    "Recommended context": {pt:"Contexto recomendado",fr:"Contexte recommandé"},
    "A situation concerning agents and their environment that supports the assessment of a signifier's relevance.": {
      pt:"Uma situação relativa aos agentes e ao ambiente que auxilia na avaliação da relevância de um signifier.",
      fr:"Une situation concernant les agents et leur environnement qui aide à évaluer la pertinence d’un signifier."
    },
    "Precondition": {pt:"Pré-condição",fr:"Précondition"},
    "A condition established by an agent for the realization of an interaction, concerning bodily, environmental, mental or cooperative aspects.": {
      pt:"Uma condição estabelecida por um agente para realizar uma interação, abrangendo aspectos corporais, ambientais, mentais ou cooperativos.",
      fr:"Une condition établie par un agent pour réaliser une interaction, concernant des aspects corporels, environnementaux, mentaux ou coopératifs."
    },
    "Postcondition": {pt:"Pós-condição",fr:"Postcondition"},
    "A desired situation expected to hold after the successful realization of an interaction.": {
      pt:"Uma situação desejada que se espera obter após a realização bem-sucedida de uma interação.",
      fr:"Une situation souhaitée devant être atteinte après la réalisation réussie d’une interaction."
    },
    "has body": {pt:"possui corpo",fr:"possède un corps"},
    "Associates an agent with a body through which it perceives and interacts with the environment.": {
      pt:"Associa um agente a um corpo por meio do qual ele percebe e interage com o ambiente.",
      fr:"Associe un agent à un corps par lequel il perçoit son environnement et interagit avec celui-ci."
    },
    "has ability": {pt:"possui habilidade",fr:"possède une capacité"},
    "Associates a body with an ability manifested by it.": {
      pt:"Associa um corpo a uma habilidade manifestada por ele.",
      fr:"Associe un corps à une capacité qu’il manifeste."
    },
    "recommends ability": {pt:"recomenda habilidade",fr:"recommande une capacité"},
    "Associates a signifier with an ability recommended to other agents for assessing relevant interaction and cooperation possibilities.": {
      pt:"Associa um signifier a uma habilidade recomendada a outros agentes para avaliar possibilidades relevantes de interação e cooperação.",
      fr:"Associe un signifier à une capacité recommandée aux autres agents pour évaluer des possibilités pertinentes d’interaction et de coopération."
    },
    "recommends context": {pt:"recomenda contexto",fr:"recommande un contexte"},
    "Associates a signifier with a situation in which it is considered relevant.": {
      pt:"Associa um signifier a uma situação em que ele é considerado relevante.",
      fr:"Associe un signifier à une situation dans laquelle il est jugé pertinent."
    },
    "signifies": {pt:"sinaliza",fr:"signale"},
    "Associates a signifier with an interaction possibility manifested through the body of an agent.": {
      pt:"Associa um signifier a uma possibilidade de interação manifestada pelo corpo de um agente.",
      fr:"Associe un signifier à une possibilité d’interaction manifestée par le corps d’un agent."
    },
    "has precondition": {pt:"possui pré-condição",fr:"possède une précondition"},
    "Associates an interaction affordance with a condition established for its realization.": {
      pt:"Associa uma affordance de interação a uma condição estabelecida para sua realização.",
      fr:"Associe une affordance d’interaction à une condition établie pour sa réalisation."
    },
    "has postcondition": {pt:"possui pós-condição",fr:"possède une postcondition"},
    "Associates an interaction affordance with a desired situation expected after its successful realization.": {
      pt:"Associa uma affordance de interação a uma situação desejada após sua realização bem-sucedida.",
      fr:"Associe une affordance d’interaction à une situation souhaitée après sa réalisation réussie."
    },
    "Five fragile electronic component boxes, approximately 15 kg each": {
      pt:"Cinco caixas frágeis com componentes eletrônicos, aproximadamente 15 kg cada",
      fr:"Cinq caisses fragiles de composants électroniques, d’environ 15 kg chacune"
    },
    "Warehouse supervisor": {pt:"Supervisor do depósito",fr:"Responsable de l’entrepôt"},
    "Fragile goods awaiting transport": {pt:"Mercadorias frágeis aguardando transporte",fr:"Marchandises fragiles en attente de transport"},
    "The load is within the executing body's carrying capacity": {
      pt:"A carga está dentro da capacidade de transporte do corpo executor",
      fr:"La charge respecte la capacité de transport du corps exécutant"
    },
    "The goods are within reach of the executing body's gripper": {
      pt:"As mercadorias estão ao alcance da garra do corpo executor",
      fr:"Les marchandises sont à portée de la pince du corps exécutant"
    },
    "A permitted route between the requested source and destination workspaces is available": {
      pt:"Existe uma rota permitida entre os Workspaces de origem e destino solicitados",
      fr:"Un itinéraire autorisé est disponible entre les espaces de travail source et destination demandés"
    },
    "The executing agent has no conflicting higher-priority task": {
      pt:"O agente executor não possui outra tarefa conflitante de maior prioridade",
      fr:"L’agent exécutant n’a pas d’autre tâche conflictuelle de priorité supérieure"
    },
    "A cooperating agent is available and agrees to assist with transport": {
      pt:"Um agente cooperante está disponível e concorda em ajudar no transporte",
      fr:"Un agent coopérant est disponible et accepte d’aider au transport"
    },
    "The goods have moved from the source workspace to the requested destination workspace": {
      pt:"As mercadorias foram transferidas do Workspace de origem para o Workspace de destino solicitado",
      fr:"Les marchandises ont été transférées de l’espace de travail source vers l’espace de travail destination demandé"
    },
    "The transported goods remain undamaged": {
      pt:"As mercadorias transportadas permanecem sem danos",
      fr:"Les marchandises transportées restent intactes"
    }
  };

  const normalize = value => value.replace(/\s+/g, " ").trim();

  function applyLanguage(language) {
    const lang = UI[language] ? language : "en";
    document.documentElement.lang = lang;
    document.querySelectorAll("[data-i18n]").forEach(el => {
      const phrase = UI[lang][el.dataset.i18n];
      if (phrase !== undefined) el.textContent = phrase;
    });
    document.querySelectorAll("[data-i18n-html]").forEach(el => {
      const phrase = UI[lang][el.dataset.i18nHtml];
      if (phrase !== undefined) el.innerHTML = phrase;
    });
    document.querySelectorAll("[data-i18n-placeholder]").forEach(el => {
      const phrase = UI[lang][el.dataset.i18nPlaceholder];
      if (phrase !== undefined) el.placeholder = phrase;
    });
    document.querySelectorAll(".rdf-literal").forEach(el => {
      if (!el.dataset.original) el.dataset.original = el.textContent;
      const original = el.dataset.original;
      const translated = RDF_TEXT[normalize(original.replace(/ @en$/, ""))]?.[lang];
      el.textContent = lang === "en" || !translated ? original : translated;
      if (lang !== "en" && translated) {
        el.title = "Original RDF literal: " + original;
        el.lang = lang;
      } else {
        el.removeAttribute("title");
        el.removeAttribute("lang");
      }
    });
    const picker = document.getElementById("rdf-language");
    if (picker) picker.value = lang;
    try { localStorage.setItem("bodyweb-rdf-browser-language", lang); } catch (_) {}
  }

  window.addEventListener("DOMContentLoaded", () => {
    let saved = "en";
    try { saved = localStorage.getItem("bodyweb-rdf-browser-language") || "en"; } catch (_) {}
    applyLanguage(saved);
    const picker = document.getElementById("rdf-language");
    if (picker) picker.addEventListener("change", event => applyLanguage(event.target.value));
  });
})();