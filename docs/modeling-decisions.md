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

- The consolidated **SAMOD** example in `examples/warehouse.ttl` contains
  Bob, Charlie and David, as in its design scenario. Its 12 SPARQL competency
  queries and expected results are maintained against this dataset.
- The **Docker JaCaMo + Yggdrasil** execution is an explicit controlled
  variation: Bob sees Charlie (matching), David (capable but mismatched effect)
  and Alice (insufficient capacity and context). It uses localhost HTTP IRIs
  rather than the static SAMOD example namespace.
- The executable example does not transport boxes or model live Yggdrasil
  agents. The Yggdrasil resources are static workspace/artifact descriptions;
  Bob is a live Jason/JaCaMo agent in a separate runtime.
- An explicit agent runtime, message acceptance, reachable routes, dynamic
  environmental state, and full OWL imports/reasoner consistency have **not**
  been validated as generalized features. Executable SHACL support in the
  Docker demo currently covers context and mass/capacity only.
- RDF containment is workspace-to-body (`hmas:contains`); the inverse
  `hmas:isContainedIn` is not silently inferred in the examples.

The initial source scenarios and the original diagrams are historical design
material; this repository now documents the revised ontology and implementation.
