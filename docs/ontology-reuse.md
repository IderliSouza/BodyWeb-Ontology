# Reuse of external ontologies and vocabularies

BodyWeb **does not redefine** HMAS, WoT, SHACL or QUDT concepts. It introduces
the `bw:` terms and connects them to established external terms. This document
distinguishes actual formal OWL links from vocabularies used by RDF examples
and software integrations.

## Structural reuse

| Source | External RDF term(s) | BodyWeb usage | Modeling relation |
| --- | --- | --- | --- |
| HMAS Core | `hmas:Agent` | Autonomous entity that owns a body | `bw:hasBody rdfs:domain hmas:Agent` |
| HMAS Core | `hmas:Workspace`, `hmas:contains` | A workspace locates/contains body resources | Used in instance datasets; not a new BodyWeb property |
| HMAS Core | `hmas:Artifact`, `hmas:ResourceProfile` | Embodiment as environment artifact and exposed semantic profile | `bw:Body rdfs:subClassOf` each |
| HMAS/signifiers vocabulary | `hmas:Signifier`, `hmas:exposesSignifier` | Body exposes signifiers; signifiers signal interaction possibilities | Domain of `bw:recommendsAbility`, `bw:recommendsContext`, `bw:signifies`; instance data uses `hmas:exposesSignifier` |
| SOSA/SSN | `sosa:System`, `sosa:Sensor`, `sosa:Actuator` | Optional typing of `bw:BodyComponent` instances | Dataset and `rdfs:seeAlso` references; no SOSA import or universal subclass axiom |
| BodyWeb | `bw:BodyComponent`, `bw:hasComponent` | Discoverable body parts, independently of abilities and signifiers | Domain `bw:Body`, range `bw:BodyComponent` |
| WoT TD | `td:Thing` | Web-described body and optionally Web-described components | `bw:Body rdfs:subClassOf td:Thing` |
| WoT TD | `td:InteractionAffordance` | Interaction possibility for an observer with the body, distinct from an interaction possibility of the observable agent with its environment | Disjoint with `bw:ObservableAffordance`; alternative in `bw:signifies` range |
| WoT TD | `td:ActionAffordance`, `td:PropertyAffordance`, `td:EventAffordance` | Specialized forms of Web interaction; Scenario 3 instantiates message actions | External WoT terms; illustrative forms in the static dataset, **not deployed endpoints** in Docker |
| SHACL | `sh:NodeShape` | Relevance, precondition and postcondition shape classes | `bw:RecommendedContext`, `bw:Precondition`, `bw:Postcondition` subclass `sh:NodeShape` |
| SHACL | `sh:property`, `sh:path`, `sh:class`, `sh:hasValue`, `sh:lessThanOrEquals`, `sh:equals`, `sh:node` | Executable constraints over locally assembled assessment graphs | Referenced/used in warehouse and Docker RDF data |
| QUDT | `qudt:QuantityValue`, `qudt:numericValue`, `qudt:unit`, `unit:KiloGM` | Describe weight and payload capacity | **Used by datasets**, not OWL class restrictions in the BodyWeb core ontology |
| Dublin Core Terms | `dcterms:references`, `dcterms:description` | Ontology references and instance descriptions | Metadata, not new BodyWeb relations |
| OWL/RDFS/RDF | `owl:imports`, `owl:unionOf`, `owl:disjointWith`, `rdfs:subClassOf`, `rdfs:domain`, `rdfs:range` | Formal vocabulary integration | OWL/RDFS structural axioms |

## Actual imports vs references

The OWL ontology file formally asserts `owl:imports` to HMAS Core and
the W3C WoT TD ontology. The signifier work is linked with
`dcterms:references`. SOSA, SHACL and QUDT appear via `rdfs:seeAlso` in the
ontology header and as actual RDF predicates/classes in the datasets.
**These links are not interchangeable**: `rdfs:seeAlso` and
`dcterms:references` do not imply OWL imports or import closure.

External schema and document IRIs are third-party resources. The repository's
tests parse the local graphs and execute competency queries; they do not
automatically fetch all imported graphs or prove global ontology consistency.

## Affordance alternatives

A signifier signals interaction possibilities represented by either of two
**distinct** affordance kinds, and may signal separate affordances of both kinds:

```turtle
bw:ObservableAffordance owl:disjointWith td:InteractionAffordance .

bw:signifies rdfs:domain hmas:Signifier ;
    rdfs:range [
        a owl:Class ;
        owl:unionOf (bw:ObservableAffordance td:InteractionAffordance)
    ] .
```

In [Scenario 3](../samod/scenario-03/scenario.md), each body exposes a
message action using `td:hasActionAffordance`, `td:hasInputSchema`,
`td:hasForm`, [WoT Hypermedia Controls](https://www.w3.org/2019/wot/hypermedia)
and [WoT JSON Schema](https://www.w3.org/2019/wot/json-schema). Charlie's `FragileTransportSignifier` signals both the message action and
fragile/cooperative transport possibilities. David's `FastTransportSignifier`
signals the fast-transport possibility. The form targets are illustrative.

A direct WoT interaction can be a `td:ActionAffordance`,
`td:PropertyAffordance`, or `td:EventAffordance` when an actual
corresponding interface is available. The **current Yggdrasil Docker demo**
does **not** make a robot callable: Charlie's body exposes a signifier that signals an
`bw:ObservableAffordance` as RDF. Bob reads and evaluates the description;
Bob sends Charlie a local Jason `achieve` request, and Charlie's
goal-activation plan logs a CHECK. This is not a WoT endpoint,
a formal commitment, or physical transportation.

Only observable affordances have BodyWeb preconditions and postconditions:

```turtle
bw:hasPrecondition rdfs:domain bw:ObservableAffordance ;
    rdfs:range bw:Precondition .

bw:hasPostcondition rdfs:domain bw:ObservableAffordance ;
    rdfs:range bw:Postcondition .
```

A union range does not automatically classify an untyped instance into a
particular alternative; explicit instance typing remains useful. A signifier
can point to multiple distinct resources, for example (illustrative, not a
claim that the warehouse demo deploys a Web interface):

```turtle
ex:TransportSignifier a hmas:Signifier ;
    bw:signifies ex:TransportGoods, ex:StatusInterface .

ex:TransportGoods a bw:ObservableAffordance ;
    bw:hasPrecondition ex:LoadCondition ;
    bw:hasPostcondition ex:DeliveryCondition .

ex:StatusInterface a td:InteractionAffordance .
```

OWL domains are entailment axioms, not input validation. Using BodyWeb's
condition properties on a known WoT interaction would infer that it is also
an observable affordance, contradicting their declared disjointness.

## SHACL and QUDT in practice

The `examples/warehouse.ttl` SAMOD dataset provides a capacity value as
a `qudt:QuantityValue` with `qudt:numericValue 20.0` and
`qudt:unit unit:KiloGM`. Its SHACL shape tests
`sh:lessThanOrEquals` on local normalized decimal cargo/capacity values.
The JaCaMo CArtAgO Java artifact retrieves distributed RDF resources,
prepares the local comparison graph and runs Jena SHACL. The Docker example also follows `bw:hasComponent` to an RDF-described
precision gripper (typed as a SOSA actuator), compares its synthetic 2D
position and maximum reach with the cargo position in the same frame and
checks computed reach evidence with SHACL. This is an application-level
geometrical computation: SHACL alone does not calculate distances.
Route availability, priorities and real-world kinematics are not validated.

See [the SAMOD conceptual structure](../samod/scenario-02/diagram.md),
[modeling decisions](modeling-decisions.md) and
[the running Docker experiment](../experiments/jacamo-yggdrasil/).

## Component integration without mandatory SOSA or WoT typing

`bw:hasComponent` expresses body-part membership independently from
`bw:hasAbility`, `hmas:exposesSignifier`, and `bw:signifies`.
A component may have several RDF types: `bw:BodyComponent, sosa:Actuator`
for the gripper, `bw:BodyComponent, td:Thing, sosa:Sensor` for the camera,
or simply `bw:BodyComponent` for wheels without an asserted SOSA/WoT role.
These are instance-level decisions; `bw:BodyComponent` is *not* defined as
an OWL subclass of `sosa:System` or `td:Thing`.
The RDF Browser explains the discovery and precondition assessment pattern.
