# Scenario 2 — Updated conceptual diagram and vocabulary provenance

This structural view identifies **which ontology supplies each term**.
Dashed edges show contextual/type alternatives rather than a second
instantiated agent or a guaranteed Web API.

```mermaid
flowchart TB
    subgraph HMAS["HMAS Core / signifier vocabulary (reused)"]
      Agent["hmas:Agent"]
      WS["hmas:Workspace"]
      Art["hmas:Artifact"]
      RP["hmas:ResourceProfile"]
      Sig["hmas:Signifier"]
    end
    subgraph WOT["W3C WoT Thing Description (reused)"]
      Thing["td:Thing"]
      IA["td:InteractionAffordance"]
      Act["td:ActionAffordance"]
      Prop["td:PropertyAffordance"]
      Event["td:EventAffordance"]
    end
    subgraph BW["BodyWeb (defined here)"]
      Body["bw:Body"]
      Component["bw:BodyComponent"]
      Ability["bw:Ability"]
      OA["bw:ObservableAffordance"]
      RC["bw:RecommendedContext"]
      Pre["bw:Precondition"]
      Post["bw:Postcondition"]
    end
    subgraph SOSA["SOSA/SSN — optional component types"]
      Sensor["sosa:Sensor"]
      Actuator["sosa:Actuator"]
      System["sosa:System"]
    end
    subgraph SHACL["W3C SHACL (reused)"]
      Node["sh:NodeShape"]
    end
    subgraph QUDT["QUDT (used in data instances)"]
      Quantity["qudt:QuantityValue"]
      Mass["qudt:numericValue"]
      Unit["qudt:unit → unit:KiloGM"]
    end

    Agent -->|"bw:hasBody"| Body
    WS -->|"hmas:contains"| Body
    Body -->|"subClassOf"| Thing
    Body -->|"subClassOf"| Art
    Body -->|"subClassOf"| RP
    Body -->|"bw:hasComponent"| Component
    Component -.->|"optional rdf:type"| Sensor
    Component -.->|"optional rdf:type"| Actuator
    Component -.->|"optional rdf:type"| System
    Component -.->|"optional rdf:type"| Thing
    Body -->|"bw:hasAbility"| Ability
    Body -->|"hmas:exposesSignifier"| Sig
    Sig -->|"bw:recommendsAbility"| Ability
    Sig -->|"bw:recommendsContext"| RC
    Sig -->|"bw:signifies"| OA
    Sig -->|"bw:signifies"| IA
    OA -.->|"owl:disjointWith"| IA
    IA -->|"WoT subtype"| Act
    IA -->|"WoT subtype"| Prop
    IA -->|"WoT subtype"| Event
    RC -->|"subClassOf"| Node
    Pre -->|"subClassOf"| Node
    Post -->|"subClassOf"| Node
    OA -->|"bw:hasPrecondition"| Pre
    OA -->|"bw:hasPostcondition"| Post
    Ability -.->|"capacity described in data"| Quantity
    Quantity --> Mass
    Quantity --> Unit
```

**Reading the diagram:** `bw:signifies` has an OWL **union** of
`bw:ObservableAffordance` and `td:InteractionAffordance` as its
range. A signifier may signal either kind of interaction possibility, or separate
affordances of both kinds; it does not assert both types for any one object. Both BodyWeb
condition properties have only `bw:ObservableAffordance` as their domain.
Body components are *not* automatically SOSA systems or WoT Things: the
additional types are asserted only on compatible instances. A component can
provide evidence for evaluating a precondition without becoming an ability
or a signifier. Gripper reach in the executable example uses synthetic 2D data.
WoT interface subtypes are
shown as vocabulary context, **not** deployed HTTP endpoints in the
JaCaMo/Yggdrasil experiment. QUDT is a dataset-level integration for
weights and capacities; it is not an OWL superclass of ability.

For a detailed source-to-term mapping, see
[ontology reuse](../../docs/ontology-reuse.md).
