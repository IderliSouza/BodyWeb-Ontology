# Changelog

## 0.2.1 — Explicit ontology reuse and affordance alternatives

- Expose HMAS Core, WoT Thing Description, SHACL, QUDT and Dublin Core
  provenance in the ontology documentation and source-grouped SAMOD diagram.
- Formalize the OWL union of observable and WoT interaction affordances
  for signifiers and condition relations while retaining disjointness.
- Clarify actual OWL imports versus external terms used in example datasets.
- Add ontology-regression tests for imported terms and OWL union expressions.

## 0.2.0 — BodyWeb semantics and executable JaCaMo/Yggdrasil demo

- Model observable agent behaviors with `bw:ObservableAffordance`, disjoint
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
