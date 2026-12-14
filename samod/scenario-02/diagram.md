# Scenario 2 — Updated conceptual diagram

This diagram reflects the current BodyWeb vocabulary, **not** an untouched
transcription of the earlier SAMOD source illustration.

```mermaid
flowchart TD
    Agent["hmas:Agent"] -->|"bw:hasBody"| Body["bw:Body"]
    Body -->|"rdfs:subClassOf"| Thing["td:Thing"]
    Body -->|"rdfs:subClassOf"| Artifact["hmas:Artifact"]
    Body -->|"rdfs:subClassOf"| Profile["hmas:ResourceProfile"]
    Workspace["hmas:Workspace"] -->|"hmas:contains"| Body
    Body -->|"bw:hasAbility"| Ability["bw:Ability"]
    Body -->|"hmas:exposesSignifier"| Signifier["hmas:Signifier"]
    Signifier -->|"bw:recommendsAbility"| Ability
    Signifier -->|"bw:recommendsContext"| Context["bw:RecommendedContext / sh:NodeShape"]
    Signifier -->|"bw:signifies"| Observable["bw:ObservableAffordance"]
    Signifier -.->|"bw:signifies (when an HTTP API exists)"| TD["td:InteractionAffordance"]
    Observable -->|"bw:hasPrecondition"| Pre["bw:Precondition / sh:NodeShape"]
    Observable -->|"bw:hasPostcondition"| Post["bw:Postcondition / sh:NodeShape"]
```

**Important:** ObservableAffordance and TD InteractionAffordance are disjoint.
A signifier may point to either, but a behavior observed through a body is
not automatically a directly callable Web operation. Context shapes indicate
relevance; precondition shapes describe requirements; postconditions describe
expected effects. SHACL validation and goal matching take place in the
observer, not as automated inference performed by the ontology.
