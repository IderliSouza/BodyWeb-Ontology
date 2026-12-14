# Modeling decisions and limitations (v0.2)

## Semantic distinctions

- A `bw:Body` is the Web embodiment of an `hmas:Agent`, not an agent
  itself. A body specializes `td:Thing`, `hmas:Artifact`, and
  `hmas:ResourceProfile`.
- Abilities belong to **bodies** via `bw:hasAbility`. Signifiers are
  exposed through `hmas:exposesSignifier`; `bw:recommendsAbility` names a
  recommended observer ability, not a mandatory condition.
- `bw:ObservableAffordance` describes a behavior/effect an agent might
  execute. It is **disjoint with** `td:InteractionAffordance`, describing a
  directly available Web interaction. `bw:signifies` does not equate them.
- `bw:RecommendedContext`, `bw:Precondition` and `bw:Postcondition`
  specialize `sh:NodeShape`. Context assesses **relevance**, not eligibility;
  preconditions describe eligibility; postconditions specify expected effects.
- QUDT kilograms and SHACL Core comparisons are used in the warehouse
  examples. The evaluator explicitly projects comparable numeric values into
  a local assessment graph before SHACL validation.
- Private goals belong to the BDI agent. Comparing a goal with RDF-described
  postconditions is an application-level decision: the JaCaMo experiment
  recognizes a specific destination-equality SHACL pattern, not generic
  goal/effect reasoning.

## Design example versus executable experiment

- The static `examples/warehouse.ttl` is the **SAMOD design dataset** with
  Bob, Charlie and David, and 12 SPARQL competency questions maintained
  against that dataset.
- The **JaCaMo + Yggdrasil Docker experiment** is a distinct live variant:
  Bob evaluates Charlie (fragile transport, 20 kg), David (fast handling,
  30 kg) and Alice (small parcels, 10 kg). Only Charlie satisfies all checks.
- DockA starts without agent bodies. Each real Jason agent enters the
  **JaCaMo local workspace** and publishes its body RDF to Yggdrasil with
  HTTP POST, so the server's artifact resources are created dynamically.
  This is not the native Yggdrasil `join` operation, which is disabled.
- A CArtAgO Java artifact navigates Web RDF resources and invokes **Apache
  Jena SHACL**, without Python. Yggdrasil can enrich descriptions with its
  operational signifiers, which the evaluator must distinguish from the
  agent-authored BodyWeb signifier.
- Bob currently waits for **three** published bodies and sends the selected
  Charlie a Jason `achieve` message. Charlie logs an activated goal, but
  no physical transportation, autonomous acceptance protocol or Web
  `td:ActionAffordance` endpoint is implemented.
- SHACL checks demonstrate relevant context and mass/capacity only.
  Route, reachability, priorities, commitments and generic postcondition
  reasoning remain open research questions.

The older standalone Python SHACL navigation prototype has been retired;
only the separate ontology/SPARQL/static-browser Python tooling remains.
