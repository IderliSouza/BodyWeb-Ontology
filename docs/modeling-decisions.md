# Modeling decisions and limitations (v0.2)

## Semantic distinctions

- A `bw:Body` is the Web embodiment of a `hmas:Agent`, not an agent itself.
  A body specializes `td:Thing`, `hmas:Artifact`, and `hmas:ResourceProfile`.
- Abilities belong to **bodies** via `bw:hasAbility`. Signifiers are exposed
  through `hmas:exposesSignifier`; `bw:recommendsAbility` names a recommended
  observer ability, not a compulsory condition.
- The ontology structurally reuses HMAS Core and W3C WoT TD by OWL import;
  it uses SHACL and QUDT terms by reference and in datasets without falsely
  declaring them imported. The complete term/source mapping is in
  [ontology-reuse.md](ontology-reuse.md).
- `bw:ObservableAffordance` describes a behavior/effect an agent might execute.
  It is **disjoint with** `td:InteractionAffordance`, which describes a Web
  interaction such as a callable TD action. `bw:signifies` does not force both
  kinds to be the same RDF type. Its `rdfs:range` is an explicit `owl:unionOf`
  these two alternatives. The domains of `bw:hasPrecondition` and
  `bw:hasPostcondition` use the same union pattern, permitting either
  affordance type without collapsing their disjointness.
- `bw:RecommendedContext`, `bw:Precondition` and `bw:Postcondition`
  specialize `sh:NodeShape`. Context assesses **relevance**, not eligibility;
  preconditions describe eligibility; postconditions specify expected results.
- The example uses QUDT kilograms and SHACL Core comparisons. Dynamic values
  are projected by the evaluating agent into a local assessment graph before
  SHACL validation. The ontology does not implement such data binding itself.
- An agent's private goal belongs in the BDI agent. Comparing that goal with
  RDF-described postconditions is an **application-level reasoning** decision;
  the JaCaMo demo has a purpose-built match rule, not generic goal planning.

## Source and execution boundaries

- `examples/warehouse.ttl` is the **static SAMOD design dataset**, with
  Bob, Charlie and David, and 12 maintained competency-query tests.
- The **Docker JaCaMo + Yggdrasil** demonstration is a separate scenario:
  Bob evaluates Charlie (fragile transport, 20 kg), David (fast handling,
  30 kg) and Alice (small parcels, 10 kg).
- Yggdrasil starts without these body resources. Each real Jason agent
  joins the **JaCaMo local workspace** and publishes its own body
  description using a live Yggdrasil HTTP POST; Yggdrasil maintains
  the resulting `hmas:contains` links.
- The Yggdrasil native HTTP `join` endpoint is disabled in this
  configuration; runtime agent participation is therefore in JaCaMo,
  while Web body artifacts are registered independently in Yggdrasil.
- A Java CArtAgO artifact retrieves HTTP RDF and validates context and
  payload capacity with Apache Jena SHACL; Python is not part of this
  runtime. Platform-generated operational signifiers are excluded from
  BodyWeb affordance evaluation.
- Bob waits for three published bodies in this controlled experiment,
  sends a Jason `achieve` request to the matching Charlie, and Charlie
  logs goal activation. The task is neither accepted as a formal
  commitment nor physically executed.
- Route accessibility, real execution, dynamic arrival/departure subscriptions,
  generic goal-to-postcondition reasoning, and full imported-OWL consistency
  are not validated features. The static SAMOD and live experiment
  should not be conflated.
- RDF containment is workspace-to-body (`hmas:contains`);
  an inverse `hmas:isContainedIn` is not silently inferred in the
  static examples.

The older standalone Python SHACL navigation prototype has been retired;
only separate ontology/SPARQL/static browser Python tooling remains.
