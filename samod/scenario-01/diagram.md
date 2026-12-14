# Scenario 1 — Conceptual diagram (revised)

```mermaid
flowchart TD
    Agent["hmas:Agent"] -->|"bw:hasBody"| Body["bw:Body"]
    Body -->|"rdfs:subClassOf"| Thing["td:Thing"]
    Body -->|"rdfs:subClassOf"| Artifact["hmas:Artifact"]
    Workspace["hmas:Workspace"] -->|"hmas:contains"| Body
    Workspace -->|"hmas:contains"| Dock["Dock A / receiving area"]
```

This diagram illustrates the updated implementation, **not** an identical
reproduction of the original SAMOD source illustration. Workspace containment
uses the forward `hmas:contains` relationship, as in the dataset.
