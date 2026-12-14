# Changelog

## Experimental branch — retired code and active integration

- Remove the superseded Python SHACL-navigation HTTP simulator, its obsolete
  schema extension and its GitHub Actions workflow.
- Remove the unused manual non-container Yggdrasil workflow and its
  configuration/smoke scripts; retain the supported Docker Compose
  end-to-end CI and the Java compile/RDF verification workflow.
- Keep the independent SAMOD/SPARQL validation and static RDF browser.
- Document the working dynamic agent-owned body publication and Charlie
  goal-trigger flow rather than the older static Alice-candidate experiment.


## 0.2.0 — BodyWeb semantics and executable JaCaMo/Yggdrasil demo

- Model observable agent behaviors with `bw:ObservableAffordance`, disjoint
  from WoT `td:InteractionAffordance`.
- Model context relevance, preconditions and postconditions as SHACL NodeShapes.
- Align the consolidated SAMOD dataset, diagrams, competency queries and expected
  query results with the revised vocabulary.
- Publish the reproducible **Docker Compose** experiment that builds upstream
  Yggdrasil and JaCaMo/Jason/Jena and demonstrates Bob selecting a compatible collaborator in the earlier controlled test
  among three bodies with distinct signifiers and abilities.
- Expand semantic regression tests and distinguish the SAMOD design dataset
  from the controlled execution dataset.

## 0.1.0 — Original warehouse BodyWeb model and static RDF browser
