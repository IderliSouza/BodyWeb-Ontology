# Scenario 2 — Conceptual diagram

Conceptual transcription of the figure in *Aplicação Cenário SAMOD*, p. 8. This diagram focuses on relationships rather than the multiplicity markers visible in the original illustration; no OWL cardinality restrictions are asserted in the published ontology.

```mermaid
flowchart TB
    A["hmas:Agent"]
    B["bw:Body"]
    T["td:Thing"]
    Art["hmas:Artifact"]
    RP["hmas:ResourceProfile"]
    W["hmas:Workspace"]
    S["hmas:Signifier"]
    Ab["bw:Ability"]
    C["bw:RecommendedContext"]
    IA["td:InteractionAffordance"]
    Pre["bw:Precondition"]
    Post["bw:Postcondition"]

    A -->|"bw:hasBody"| B
    B -->|"rdfs:subClassOf"| T
    B -->|"rdfs:subClassOf"| Art
    B -->|"rdfs:subClassOf"| RP
    W -->|"hmas:contains"| B
    B -->|"bw:hasAbility"| Ab
    B -->|"hmas:exposesSignifier"| S
    S -->|"bw:recommendsAbility"| Ab
    S -->|"bw:recommendsContext"| C
    S -->|"bw:signifies"| IA
    IA -->|"bw:requiresAbility"| Ab
    IA -->|"bw:hasPrecondition"| Pre
    IA -->|"bw:hasPostcondition"| Post
```

**Implementation note:** the diagram adopts the predicates used by the currently published BodyWeb Turtle, including workspace-to-body `hmas:contains`, and uses the `bw:` namespace for its local relationships. This is an implementation-aligned transcription, not a pixel-identical reproduction of the PDF figure.
