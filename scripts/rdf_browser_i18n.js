/* BodyWeb RDF Browser translations. Presentation only: Turtle data and RDF IRIs are unchanged. */
(() => {
  "use strict";
  const UI = {
    en: {
      componentUsage: "Using body components: follow bw:hasComponent from bw:Body to bw:BodyComponent. The component may also be a sosa:Actuator, sosa:Sensor, sosa:System or td:Thing, but none is required. Keep bw:hasAbility on the body and hmas:exposesSignifier independent. To check GoodsWithinGripperReach, obtain gripper position, cargo position, common coordinate frame and maximum reach; calculate distance using the application, then validate the resulting precondition evidence with SHACL. Example positions are synthetic, not live sensor data.",
      affordanceDistinction: "A signifier is a perceptible cue that signals an interaction possibility. Observable affordances concern the observable agent's interactions with its environment; WoT interaction affordances concern the observer's interactions with the body. A signifier can signal separate affordances of both kinds. BodyWeb preconditions and postconditions apply only to observable affordances.",
      navOntology: "Ontology", navExternal: "Reused vocabularies", externalHeading: "Reused external terms", externalIntro: "Open a term to see its actual ontology references and warehouse uses, or follow its canonical IRI. No external ontology is copied or redefined.", externalOrigin: "Vocabulary", navDataset: "Warehouse dataset", navSource: "Source on GitHub",
      language: "Language", back: "← Ontology overview", sourceLabel: "Source",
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
      noUsage: "No references in this source.",
      navExamples: "Examples",
      navAbout: "About",
      conceptHeading: "BodyWeb Ontology",
      conceptIntro: "A vocabulary for representing the Web embodiment of autonomous agents, their components, abilities and signifiers that signal interaction possibilities.",
      ownClasses: "BodyWeb classes",
      ownProperties: "BodyWeb properties",
      superclasses: "Superclasses",
      domain: "Domain",
      range: "Range",
      formalRelations: "Formal ontology relations",
      formalIntro: "Declared subclass, domain, range and disjointness axioms. An OWL union represents alternatives, not independent domain or range assertions.",
      noFormal: "No formal relation is asserted for this term in BodyWeb.",
      otherReferences: "Other ontology references",
      exampleLinks: "Examples of use",
      instanceDisclaimer: "These are illustrative dataset statements, not additional BodyWeb axioms.",
      openDataset: "Browse the SAMOD dataset",
      exampleStatements: "Show dataset statements",
      rawStatements: "Raw outgoing RDF statements",
      coreReuse: "Core reused terms",
      coreReuseIntro: "External concepts used in the BodyWeb model and its structural examples. Open a term to see the actual source relations and the original IRI.",
      formalLink: "Formal relation",
      exampleLink: "Reference or example use",
      complementaryTerms: "Complementary WoT affordance types",
      exampleOverview: "The warehouse scenario illustrates the ontology with agents, bodies, signifiers and SHACL/QUDT constraints. It is not part of the ontology itself.",
      technicalIndex: "Technical RDF index",
      technicalIntro: "Complete reference index, including RDF/OWL syntax, SHACL operators, QUDT quantities and dataset-specific terms. This is not a list of BodyWeb-defined concepts.",
      scenarioLinks: "Scenarios and validation",
      scenarioOne: "Scenario 1 — Warehouse observation",
      scenarioTwo: "Scenario 2 — Analysing agents",
      scenarioThree: "Scenario 3 — Requesting transport through a message",
      experiment: "JaCaMo + Yggdrasil experiment",
      downloadDataset: "Download dataset (Turtle)",
      downloadOntology: "Download ontology (Turtle)",
      version: "Version",
      importsHeading: "Formal imports",
      importsIntro: "OWL imports declare dependencies on other ontologies.",
      referencesHeading: "References",
      referencesIntro: "References identify relevant work; they do not import its axioms.",
      seeAlsoHeading: "Complementary vocabularies",
      seeAlsoIntro: "Additional resources and vocabularies; these are not OWL imports.",
      structuralExamples: "Structural examples"
    },
    pt: {
      componentUsage: "Como utilizar componentes corporais: siga bw:hasComponent de bw:Body para bw:BodyComponent. Um componente também pode ser sosa:Actuator, sosa:Sensor, sosa:System ou td:Thing, mas nenhum desses tipos é obrigatório. bw:hasAbility permanece no corpo, e hmas:exposesSignifier é independente. Para avaliar GoodsWithinGripperReach, obtenha as posições da garra e da carga, o mesmo referencial de coordenadas e o alcance máximo; calcule a distância na aplicação e valide a evidência resultante com SHACL. As posições do exemplo são simuladas, não medições de sensores reais.",
      affordanceDistinction: "Um signifier é uma pista perceptível que sinaliza uma possibilidade de interação. Affordances observáveis dizem respeito às interações do agente observável com o ambiente; affordances de interação WoT dizem respeito às interações do observador com o corpo. Um signifier pode sinalizar affordances distintas dos dois tipos. As pré e pós-condições da BodyWeb aplicam-se apenas às affordances observáveis.",
      navOntology: "Ontologia", navExternal: "Vocabulários reutilizados", externalHeading: "Termos externos reutilizados", externalIntro: "Abra um termo para consultar seus vínculos na ontologia e usos no depósito, ou acesse seu IRI canônico. Nenhuma ontologia externa é copiada ou redefinida.", externalOrigin: "Vocabulário", navDataset: "Dataset do depósito", navSource: "Código no GitHub",
      language: "Idioma", back: "← Visão geral da ontologia", sourceLabel: "Fonte",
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
      noUsage: "Nenhuma referência nesta fonte.",
      navExamples: "Exemplos",
      navAbout: "Sobre",
      conceptHeading: "Ontologia BodyWeb",
      conceptIntro: "Vocabulário para representar corpos Web de agentes autônomos, seus componentes, habilidades e signifiers que sinalizam possibilidades de interação.",
      ownClasses: "Classes da BodyWeb",
      ownProperties: "Propriedades da BodyWeb",
      superclasses: "Superclasses",
      domain: "Domínio",
      range: "Alcance",
      formalRelations: "Relações formais da ontologia",
      formalIntro: "Axiomas declarados de subclasse, domínio, alcance e disjunção. Uma união OWL representa alternativas, não declarações independentes de domínio ou alcance.",
      noFormal: "Nenhuma relação formal é declarada para esse termo na BodyWeb.",
      otherReferences: "Outras referências na ontologia",
      exampleLinks: "Exemplos de uso",
      instanceDisclaimer: "Estas são declarações ilustrativas do dataset, não axiomas adicionais da BodyWeb.",
      openDataset: "Explorar dataset SAMOD",
      exampleStatements: "Mostrar triplas do dataset",
      rawStatements: "Triplas RDF de saída",
      coreReuse: "Termos centrais reutilizados",
      coreReuseIntro: "Conceitos externos utilizados no modelo BodyWeb e em seus exemplos estruturais. Abra um termo para consultar as relações de origem e o IRI original.",
      formalLink: "Relação formal",
      exampleLink: "Referência ou uso no exemplo",
      complementaryTerms: "Tipos complementares de affordances WoT",
      exampleOverview: "O cenário do depósito ilustra a ontologia com agentes, corpos, signifiers e restrições SHACL/QUDT. Não faz parte da ontologia em si.",
      technicalIndex: "Índice técnico RDF",
      technicalIntro: "Índice completo de referências, incluindo sintaxe RDF/OWL, operadores SHACL, grandezas QUDT e termos específicos do dataset. Não é uma lista de conceitos definidos pela BodyWeb.",
      scenarioLinks: "Cenários e validação",
      scenarioOne: "Cenário 1 — Observação no depósito",
      scenarioTwo: "Cenário 2 — Análise de agentes",
      scenarioThree: "Cenário 3 — Solicitação de transporte por mensagem",
      experiment: "Experimento JaCaMo + Yggdrasil",
      downloadDataset: "Baixar dataset (Turtle)",
      downloadOntology: "Baixar ontologia (Turtle)",
      version: "Versão",
      importsHeading: "Importações formais",
      importsIntro: "Importações OWL declaram dependências de outras ontologias.",
      referencesHeading: "Referências",
      referencesIntro: "As referências identificam trabalhos relevantes, mas não importam seus axiomas.",
      seeAlsoHeading: "Vocabulários complementares",
      seeAlsoIntro: "Recursos e vocabulários complementares; não são importações OWL.",
      structuralExamples: "Exemplos estruturais"
    },
    fr: {
      componentUsage: "Pour utiliser les composants corporels : suivez bw:hasComponent de bw:Body à bw:BodyComponent. Un composant peut également être sosa:Actuator, sosa:Sensor, sosa:System ou td:Thing, sans obligation. bw:hasAbility reste associé au corps et hmas:exposesSignifier est indépendant. Pour vérifier GoodsWithinGripperReach, récupérez les positions de la pince et de la cargaison, un référentiel commun et la portée maximale ; calculez la distance dans l’application puis validez la preuve avec SHACL. Les positions illustrées sont simulées, et non des mesures réelles.",
      affordanceDistinction: "Un signifier est un indice perceptible qui signale une possibilité d’interaction. Les affordances observables concernent les interactions de l’agent observable avec son environnement ; les affordances d’interaction WoT concernent les interactions de l’observateur avec le corps. Un signifier peut signaler des affordances distinctes des deux types. Les préconditions et postconditions de BodyWeb s’appliquent uniquement aux affordances observables.",
      navOntology: "Ontologie", navExternal: "Vocabulaires réutilisés", externalHeading: "Termes externes réutilisés", externalIntro: "Ouvrez un terme pour voir ses liens dans l’ontologie et ses usages dans l’entrepôt, ou suivez son IRI canonique. Aucune ontologie externe n’est copiée ni redéfinie.", externalOrigin: "Vocabulaire", navDataset: "Jeu de données de l’entrepôt", navSource: "Code sur GitHub",
      language: "Langue", back: "← Vue d’ensemble de l’ontologie", sourceLabel: "Source",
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
      noUsage: "Aucune référence dans cette source.",
      navExamples: "Exemples",
      navAbout: "À propos",
      conceptHeading: "Ontologie BodyWeb",
      conceptIntro: "Un vocabulaire pour représenter les corps Web des agents autonomes, leurs composants, capacités et signifiers qui signalent des possibilités d’interaction.",
      ownClasses: "Classes de BodyWeb",
      ownProperties: "Propriétés de BodyWeb",
      superclasses: "Superclasses",
      domain: "Domaine",
      range: "Portée",
      formalRelations: "Relations formelles de l’ontologie",
      formalIntro: "Axiomes déclarés de sous-classe, domaine, portée et disjonction. Une union OWL représente des alternatives, pas des déclarations indépendantes de domaine ou de portée.",
      noFormal: "Aucune relation formelle n’est déclarée pour ce terme dans BodyWeb.",
      otherReferences: "Autres références dans l’ontologie",
      exampleLinks: "Exemples d’utilisation",
      instanceDisclaimer: "Ces déclarations illustrent le jeu de données et ne sont pas des axiomes supplémentaires de BodyWeb.",
      openDataset: "Explorer le jeu de données SAMOD",
      exampleStatements: "Afficher les triplets du jeu de données",
      rawStatements: "Triplets RDF sortants",
      coreReuse: "Termes centraux réutilisés",
      coreReuseIntro: "Concepts externes utilisés dans le modèle BodyWeb et ses exemples structurels. Ouvrez un terme pour voir les relations sources et son IRI d’origine.",
      formalLink: "Relation formelle",
      exampleLink: "Référence ou utilisation dans l’exemple",
      complementaryTerms: "Types complémentaires d’affordances WoT",
      exampleOverview: "Le scénario de l’entrepôt illustre l’ontologie avec des agents, des corps, des signifiers et des contraintes SHACL/QUDT. Il ne fait pas partie de l’ontologie elle-même.",
      technicalIndex: "Index RDF technique",
      technicalIntro: "Index complet des références, comprenant la syntaxe RDF/OWL, les opérateurs SHACL, les quantités QUDT et les termes propres au jeu de données. Ce n’est pas une liste des concepts définis par BodyWeb.",
      scenarioLinks: "Scénarios et validation",
      scenarioOne: "Scénario 1 — Observation dans l’entrepôt",
      scenarioTwo: "Scénario 2 — Analyse des agents",
      scenarioThree: "Scénario 3 — Demande de transport par message",
      experiment: "Expérience JaCaMo + Yggdrasil",
      downloadDataset: "Télécharger le jeu de données (Turtle)",
      downloadOntology: "Télécharger l’ontologie (Turtle)",
      version: "Version",
      importsHeading: "Imports formels",
      importsIntro: "Les imports OWL déclarent des dépendances à d’autres ontologies.",
      referencesHeading: "Références",
      referencesIntro: "Les références identifient les travaux pertinents sans importer leurs axiomes.",
      seeAlsoHeading: "Vocabulaires complémentaires",
      seeAlsoIntro: "Ressources et vocabulaires supplémentaires ; ce ne sont pas des imports OWL.",
      structuralExamples: "Exemples structurels"
    }
  };

  /* Each key is the source English literal (whitespace-normalized). */
  const RDF_TEXT = {
    "An ontology for describing the Web bodies of autonomous agents, their components, abilities and signifiers that signal interaction possibilities.": {"pt": "Uma ontologia para descrever os corpos Web de agentes autônomos, seus componentes, habilidades e signifiers que sinalizam possibilidades de interação.", "fr": "Une ontologie pour décrire les corps Web des agents autonomes, leurs composants, capacités et signifiers qui signalent des possibilités d’interaction."},
    "An identifiable constituent part of an agent's body. A component may additionally be described as a SOSA system, sensor or actuator, or as a WoT Thing, when appropriate; none of those types is mandatory. Component data can provide evidence for evaluating observable-affordance preconditions. Components are distinct from abilities and signifiers.": {"pt": "Parte constituinte identificável do corpo de um agente. Um componente pode também ser descrito como sistema, sensor ou atuador SOSA, ou como Thing WoT, quando apropriado; nenhum desses tipos é obrigatório. Seus dados podem fornecer evidências para avaliar pré-condições de affordances observáveis. Componentes são distintos de habilidades e signifiers.", "fr": "Partie constitutive identifiable du corps d’un agent. Un composant peut également être un système, capteur ou actionneur SOSA, ou une Thing WoT, sans obligation. Ses données peuvent fournir des preuves pour vérifier les préconditions des affordances observables. Les composants sont distincts des capacités et des signifiers."},
    "Links a body to a constituent component that an observer can discover in its RDF description. This is a part-of-body assertion, not an ability, signifier, proof of affordance feasibility or requirement for a particular component ontology.": {"pt": "Associa um corpo a um componente constituinte descoberto em sua descrição RDF. É uma relação parte–todo, não uma habilidade, signifier, prova de viabilidade da affordance nem exigência de uma ontologia específica de componentes.", "fr": "Associe un corps à un composant constitutif découvrable dans sa description RDF. C’est une relation partie–tout, pas une capacité, un signifier, une preuve de faisabilité ni l’obligation d’une ontologie spécifique."},
    "Body component": {"pt": "Componente corporal", "fr": "Composant corporel"},
    "has component": {"pt": "possui componente", "fr": "possède un composant"},
    "A SHACL shape describing conditions to be checked before the realization of an interaction represented by an observable affordance.": {"pt": "Uma shape SHACL que descreve condições a verificar antes da realização de uma interação representada por uma affordance observável.", "fr": "Une shape SHACL décrivant les conditions à vérifier avant la réalisation d’une interaction représentée par une affordance observable."},
    "A SHACL shape describing the state expected after the successful realization of an interaction represented by an observable affordance; it does not guarantee realization or success.": {"pt": "Uma shape SHACL que descreve o estado esperado após a realização bem-sucedida de uma interação representada por uma affordance observável; não garante sua realização nem seu sucesso.", "fr": "Une shape SHACL décrivant l’état attendu après la réalisation réussie d’une interaction représentée par une affordance observable ; elle ne garantit ni sa réalisation ni sa réussite."},
    "Associates a signifier with an interaction possibility that it signals. A signifier may signal an ObservableAffordance, a WoT InteractionAffordance, or separate affordances of both kinds. The two classes remain disjoint.": {"pt": "Associa um signifier a uma possibilidade de interação que ele sinaliza. Um signifier pode sinalizar uma ObservableAffordance, uma InteractionAffordance de WoT ou affordances distintas dos dois tipos. As classes permanecem disjuntas.", "fr": "Associe un signifier à une possibilité d’interaction qu’il signale. Un signifier peut signaler une ObservableAffordance, une InteractionAffordance WoT ou des affordances distinctes des deux types. Les deux classes restent disjointes."},
    "Links an observable affordance to a SHACL condition to be checked before the corresponding interaction is realized.": {"pt": "Vincula uma affordance observável a uma condição SHACL a verificar antes da realização da interação correspondente.", "fr": "Relie une affordance observable à une condition SHACL à vérifier avant la réalisation de l’interaction correspondante."},
    "Links an observable affordance to a SHACL description of the state expected after the corresponding interaction is successfully realized.": {"pt": "Vincula uma affordance observável a uma descrição SHACL do estado esperado após a realização bem-sucedida da interação correspondente.", "fr": "Relie une affordance observable à une description SHACL de l’état attendu après la réalisation réussie de l’interaction correspondante."},
    "An ontology for describing the Web bodies of autonomous agents, their abilities and signifiers that signal interaction possibilities.": {"pt": "Uma ontologia para descrever os corpos Web de agentes autônomos, suas habilidades e signifiers que sinalizam possibilidades de interação.", "fr": "Une ontologie pour décrire les corps Web des agents autonomes, leurs capacités et les signifiers qui signalent des possibilités d’interaction."},
    "A Web representation of an autonomous agent through which the agent manifests its abilities and exposes signifiers that signal interaction possibilities. A body is not itself an agent.": {"pt": "Uma representação Web de um agente autônomo por meio da qual o agente manifesta suas habilidades e expõe signifiers que sinalizam possibilidades de interação. Um corpo não é um agente.", "fr": "Une représentation Web d’un agent autonome à travers laquelle l’agent manifeste ses capacités et expose des signifiers qui signalent des possibilités d’interaction. Un corps n’est pas un agent."},
    "An ability manifested by an agent through its body.": {"pt": "Habilidade manifestada por um agente por meio de seu corpo.", "fr": "Capacité manifestée par un agent à travers son corps."},
    "An interaction possibility of the observable agent with its environment, identifiable by another agent through signifiers exposed by its body, without the observing agent being able to invoke it directly through that body. It is distinct from a WoT InteractionAffordance.": {"pt": "Uma possibilidade de interação do agente observável com o ambiente, identificável por outro agente por meio dos signifiers expostos em seu corpo, sem que o agente observador possa acioná-la diretamente por esse corpo. Distingue-se de uma InteractionAffordance de WoT.", "fr": "Une possibilité d’interaction de l’agent observable avec son environnement, identifiable par un autre agent à travers les signifiers exposés par son corps, sans que l’agent observateur puisse l’invoquer directement par ce corps. Elle se distingue d’une InteractionAffordance WoT."},
    "A SHACL node shape used to evaluate the relevance of a signifier in an observer's situation; relevance is not an affordance precondition.": {"pt": "Shape SHACL usada para avaliar a relevância de um signifier na situação de um observador; relevância não é uma pré-condição da affordance.", "fr": "Shape SHACL utilisée pour évaluer la pertinence d’un signifier dans la situation d’un observateur ; la pertinence n’est pas une précondition de l’affordance."},
    "Associates an autonomous agent with its Web body.": {"pt": "Associa um agente autônomo ao seu corpo Web.", "fr": "Associe un agent autonome à son corps Web."},
    "Associates a body with an ability manifested by the agent through that body.": {"pt": "Associa um corpo a uma habilidade manifestada pelo agente por meio desse corpo.", "fr": "Associe un corps à une capacité manifestée par l’agent à travers ce corps."},
    "Recommends an observer's ability for understanding or using a signifier, not a mandatory capability.": {"pt": "Recomenda uma habilidade do observador para compreender ou utilizar um signifier, sem tornar essa habilidade obrigatória.", "fr": "Recommande une capacité de l’observateur pour comprendre ou utiliser un signifier, sans rendre cette capacité obligatoire."},
    "Connects a signifier with a SHACL shape indicating a relevant observation context.": {"pt": "Conecta um signifier a uma shape SHACL que indica um contexto de observação relevante.", "fr": "Associe un signifier à une shape SHACL indiquant un contexte d’observation pertinent."},
    "BodyWeb Ontology": {
      pt: "Ontologia BodyWeb",
      fr: "Ontologie BodyWeb"
    },
    "An ontology for representing the embodiment of autonomous agents on the Web, supporting the manifestation of bodily abilities, interaction possibilities, autonomy and cooperation.": {
      pt: "Uma ontologia para representar a corporeidade de agentes autônomos na Web, incluindo a manifestação de habilidades corporais, possibilidades de interação, autonomia e cooperação.",
      fr: "Une ontologie pour représenter l’incarnation des agents autonomes sur le Web, notamment leurs capacités corporelles, les possibilités d’interaction, l’autonomie et la coopération."
    },
    "Body": {pt:"Corpo",fr:"Corps"},
    "Ability": {pt:"Habilidade",fr:"Capacité"},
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
    "has precondition": {pt:"possui pré-condição",fr:"possède une précondition"},
    "has postcondition": {pt:"possui pós-condição",fr:"possède une postcondition"},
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