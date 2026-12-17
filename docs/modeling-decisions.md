# Modeling decisions and limitations (v0.2)

## Semantic distinctions

- A `bw:Body` is the Web embodiment of a `hmas:Agent`, not an agent itself.
  A body specializes `td:Thing`, `hmas:Artifact`, and `hmas:ResourceProfile`.
- Each of Charlie's and David's bodies exposes one component-themed signifier (precision robotic arm and high-speed motorized wheels respectively). This is a perceptible description, not a formal `hasComponent` assertion.
- Abilities belong to **bodies** via `bw:hasAbility`. Signifiers are exposed
  through `hmas:exposesSignifier` and signal interaction possibilities.
  `bw:recommendsAbility` names a recommended
  observer ability, not a compulsory condition.
- The ontology structurally reuses HMAS Core and W3C WoT TD by OWL import;
  it uses SHACL and QUDT terms by reference and in datasets without falsely
  declaring them imported. The complete term/source mapping is in
  [ontology-reuse.md](ontology-reuse.md).
- `bw:ObservableAffordance` represents an interaction possibility of the
  observable agent with its environment that an observer can identify through
  signifiers exposed by its body, without the observer directly invoking the
  interaction through that body. It is **disjoint with**
  `td:InteractionAffordance`, which describes an interaction possibility
  for the observer with the observable agent's body, such as submitting a message. `bw:signifies` does not force both
  kinds to be the same RDF type. Its `rdfs:range` is an explicit `owl:unionOf`
  these two alternatives. A signifier can signal separate affordances of
  both types. The domains of `bw:hasPrecondition` and `bw:hasPostcondition`
  are exclusively `bw:ObservableAffordance`. Applying these BodyWeb
  properties to an explicitly typed WoT interaction would imply an
  observable affordance as well, conflicting with their disjointness.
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

- `examples/warehouse.ttl` is the static SAMOD design dataset, with Bob,
  Charlie and David, and 13 maintained competency queries. Scenario 3 describes message submission
  using distinct WoT action affordances and illustrative form targets; it
  does not add BodyWeb conditions or require new ontology terms.
- The Docker JaCaMo + Yggdrasil demonstration uses these same three agents:
  Bob (supervisor), Charlie (fragile transport, 20 kg), David (fast transport,
  20 kg). Bob publishes a body but excludes it from candidate evaluation.
- Yggdrasil starts without bodies. Each agent joins the JaCaMo local
  workspace, owns a separate CArtAgO BodyArtifact exposing its body URI,
  and publishes the body graph via HTTP POST. The patched Yggdrasil stores
  that graph unchanged, linking its canonical body IRI directly from the workspace.
- The native Yggdrasil HTTP join endpoint is disabled. The body artifact
  and Web description are connected by URI, not a native CArtAgO extension.
- The shared CArtAgO `bodyWebClient` artifact retrieves HTTP RDF and validates
  context and capacity with Apache Jena SHACL. Body identities and addresses
  are configured in `main.jcm`; workspace discovery excludes the observer
  by body URI and keeps scan results separately per observer. The transport
  policy receives the domain vocabulary namespace and task from the agent. Bob discovers candidates via
  Web containment, not by focusing on other agents' CArtAgO artifacts.
- Bob waits for two peer bodies, sends a Jason achieve request to Charlie,
  and Charlie logs goal activation. No commitment or actual transport occurs.
  Goal matching recognizes a particular destination-equality pattern rather
  than generalized planning or proof of a future effect.
- Route accessibility, reachability, priorities, event-driven discovery,
  generic goal-to-postcondition reasoning, and full imported-OWL consistency
  are not validated features. The static dataset and live experiment
  should not be conflated.
- RDF containment is workspace-to-body (`hmas:contains`); the inverse is
  not silently inferred in the static examples.

The older standalone Python SHACL navigation prototype has been retired;
only separate ontology/SPARQL/static browser Python tooling remains.
