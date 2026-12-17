## Unreleased — BodyComponent and component-derived precondition evidence (v0.3.0)

- Define `bw:BodyComponent` and `bw:hasComponent` without forcing SOSA/SSN or WoT types on every component. Reuse `sosa:Actuator`, `sosa:Sensor`, and `td:Thing` on relevant instances only.
- Model gripper, wheels and camera components independently of body abilities and signifiers; add simulated common-frame geometry and a SHACL-reach precondition case.
- Add SAMOD competency queries Q10–Q11 (15 queries total), Java assessment and negative geometry tests, translated RDF Browser guidance, and updated documentation.

## Unreleased — restored transport-oriented signifiers

- Restore `FragileTransportSignifier`, `FastTransportSignifier`, and `TransportFragileGoods` across the model examples, documentation, queries and tests. Component structure is not asserted by signifiers; no `hasComponent` relationship has been added.
- Preserve later fixes to CI, Docker, tests and runtime transport assessment.

## Unreleased — transport component signifier naming

- Rename Charlie's `FragileTransportSignifier` to `PrecisionArmSignifier` and David's `FastTransportSignifier` to `FastWheelsSignifier`, communicating precision-arm and high-speed-wheel body features while retaining one signifier per body.
- Rename Charlie's observable affordance `TransportFragileGoods` to `CarefulTransport`; preserve the existing cooperative observable affordance, message `td:InteractionAffordance` links, SHACL conditions, and Jason transport request.
- Align SAMOD queries, expected results, RDF datasets, runtime bodies, documentation, and identifier-specific tests.

# Changelog

## Experiment terminology alignment

- Align the Java and AgentSpeak operation names, assessment variables and
  log messages with BodyWeb concepts. Distinguish recommended-context
  relevance, the capacity precondition and destination postcondition pattern
  matching; preserve the executable transport assessment policy and RDF graphs.

## Terminology alignment

- Clarify signifiers as cues that signal interaction possibilities, and
  observable affordances as interaction possibilities of the observable agent
  with its environment. Align RDF annotations, browser translations, SAMOD
  documentation and experiment explanations without changing OWL axioms.

## Configurable BodyWeb client

- Parameterize body publication addresses, resource slugs, RDF files and
  publisher identifiers; remove fixed scenario names and Web addresses from Java.
- Discover peers by Web containment, exclude the calling body by URI and
  keep scan results per observer. Pass routing and transport vocabulary from Jason.
- Separate the transport assessment policy and test publication/discovery
  using alternative HTTP addresses and resource names.

## SAMOD Scenario 3 — Message interaction

- Describe an individually addressed `td:ActionAffordance` on each agent body
  in the static warehouse dataset.
- Add a competency question for discovering Charlie’s message action, form
  target and input type, with regression tests and an instance diagram.
- Keep the ontology at 0.2.2 and distinguish illustrative Web message forms
  from the existing Jason achievement request in the executable experiment.

## 0.2.2 — Observable affordance conditions

- Restrict `bw:hasPrecondition` and `bw:hasPostcondition` to
  `bw:ObservableAffordance`.
- Retain the union range of `bw:signifies` and disjointness between
  observable and WoT interaction affordances. A signifier can signal
  distinct affordances of either or both kinds.
- Align the conceptual diagram, documentation, RDF browser and regression tests.

## Current main — Dynamic agent-owned bodies and runtime goal activation

- Integrate the validated JaCaMo/Yggdrasil experiment: Bob, Charlie,
  David and Alice are real Jason agents in the Docker runtime.
- Start DockA without preloaded bodies; each agent publishes a body
  description via HTTP POST on JaCaMo workspace entry.
- Discover dynamic Yggdrasil artifact links and ignore Yggdrasil's
  platform-generated signifiers when evaluating BodyWeb signifiers.
- Evaluate context and capacity with Java CArtAgO / Apache Jena SHACL,
  and activate Charlie's Jason goal through an `achieve` message
  (CHECK only; no physical action).
- Remove superseded Python SHACL-navigation and obsolete manual
  Yggdrasil scripts/workflows while preserving OWL 0.2.1 and the
  static RDF browser/SAMOD validation.


## 0.2.1 — Explicit ontology reuse and affordance alternatives

- Expose HMAS Core, WoT Thing Description, SHACL, QUDT and Dublin Core
  provenance in the ontology documentation and source-grouped SAMOD diagram.
- Formalize the OWL union of observable and WoT interaction affordances
  for signifiers and condition relations while retaining disjointness.
- Clarify actual OWL imports versus external terms used in example datasets.
- Add ontology-regression tests for imported terms and OWL union expressions.

## 0.2.0 — BodyWeb semantics and executable JaCaMo/Yggdrasil demo

- Model interaction possibilities of the observable agent with its environment using `bw:ObservableAffordance`, disjoint
  from WoT `td:InteractionAffordance`.
- Model context relevance, preconditions and postconditions as SHACL NodeShapes.
- Align the consolidated SAMOD dataset, diagrams, competency queries and expected
  query results with the revised vocabulary.
- Publish the reproducible **Docker Compose** experiment that builds upstream
  Yggdrasil and JaCaMo/Jason/Jena and demonstrates Bob selecting only Charlie
  among three bodies with distinct signifiers and abilities.
- Expand semantic regression tests and distinguish the SAMOD design dataset
  from the controlled execution dataset.

## 0.1.0 — Original warehouse BodyWeb model and static RDF browser
