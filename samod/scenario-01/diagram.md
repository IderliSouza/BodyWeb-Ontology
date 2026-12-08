# Scenario 1 — Conceptual diagram

Reconstructed from the source figure in *Aplicação Cenário SAMOD*, p. 2. This is a conceptual view of the source, not a generated OWL class diagram.

```mermaid
flowchart TB
    A["hmas:Agent"]
    B["bw:Body"]
    T["td:Thing"]
    R["hmas:Artifact"]
    W["hmas:Workspace"]
    A -->|"bw:hasBody"| B
    B -->|"rdfs:subClassOf"| T
    B -->|"rdfs:subClassOf"| R
    B -->|"hmas:isContainedIn (source figure)"| W
```

**Dataset implementation:** `ex:receivingArea hmas:contains ex:bobBody, ex:charlieBody, ex:davidBody`. The source figure labels the containment relation in the opposite direction; this distinction is retained rather than silently reconciled.
