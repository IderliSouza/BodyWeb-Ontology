# Experiment: semantically verifiable warehouse transport

This **branch-only experiment** reuses the existing BodyWeb ontology and warehouse dataset without changing either file. It extends one concrete task with industrial domain vocabularies and before/after RDF snapshots.

## Domain vocabularies used

| Domain term | Linked vocabulary | Meaning in this example |
| --- | --- | --- |
| `saref:Actuator` | [ETSI SAREF](https://saref.etsi.org/core/Actuator) | Charlie's robotic gripper as an actuator |
| `sosa:Actuator` | [W3C SOSA](https://www.w3.org/TR/vocab-ssn/) | The same gripper is a device for actuation |
| `s4inma:ProductionEquipment` | [ETSI SAREF4INMA](https://saref.etsi.org/saref4inma/v2.1.1/) | An inspection station at the destination (factory context) |
| `qudt:QuantityValue`, `unit:KiloGM` | [QUDT](https://qudt.org/) | Comparable masses of cargo (15 kg) and carrying capacity (20 kg) |
| `hmas:Workspace`, `hmas:contains` | HMAS Core | Cargo's source/destination locations |
| `bw:hasPrecondition`, `bw:hasPostcondition` | BodyWeb | Reusable conditions tied to the affordance |

SAREF classifies the gripper but does not provide a specialized robotic gripper class in this example; no claim is made that `saref:Actuator` *means* "robotic arm". SAREF4INMA classifies the inspection station, **not** Charlie's body as production machinery. Vocabulary IRIs are used directly; no remote imports or inference are required to run the example. This is a local integration demonstration, not a fully validated ontology alignment.

## Scenario

Bob requests that **one 15 kg box**, `demo:box01`, from the original five-box shipment be moved from `ex:DockA` to `ex:ZoneB` using `ex:RequestFragileTransport`. This avoids treating the entire five-box shipment as if it weighed only 15 kg.

The generic affordance still has its original BodyWeb pre/postconditions. **Only `demo:request01`** assigns concrete origin, destination, cargo and executor.

### Charlie's body is central to the integration

The domain overlay **explicitly repeats**, for readability, the BodyWeb assertions already present in `examples/warehouse.ttl`: `ex:charlie bw:hasBody ex:charlieBody`, `ex:charlieBody a bw:Body`, its three `bw:hasAbility` links, and `hmas:exposesSignifier ex:FragileTransportSignifier`. The signifier also points to its recommended abilities/context and the two interaction affordances via `bw:signifies`.

### End-to-end RDF path for the requested interaction

The concrete request identifies `ex:RequestFragileTransport`. The **signifier announces that affordance**, and **the affordance itself owns its generic preconditions and postconditions**. Neither Charlie's body nor the signifier owns the conditions.

```mermaid
flowchart TD
    A["ex:charlie · hmas:Agent"] -->|"bw:hasBody"| B["ex:charlieBody · bw:Body"]
    B -->|"bw:hasAbility"| Ab["ex:GripperPressureControl · bw:Ability"]
    B -->|"hmas:exposesSignifier"| S["ex:FragileTransportSignifier · hmas:Signifier"]
    S -->|"bw:signifies"| IA["ex:RequestFragileTransport · td:InteractionAffordance"]
    IA -->|"bw:hasPrecondition"| P["LoadWithinCarryingCapacity, GoodsWithinGripperReach, RouteBetweenWorkspacesAvailable, NoConflictingHigherPriorityTask"]
    IA -->|"bw:hasPostcondition"| O["GoodsTransferredBetweenWorkspaces, GoodsRemainUndamaged"]
    R["demo:request01"] -->|"demo:affordance"| IA
    R -->|"demo:executor"| B
    Ab -->|"demo:realizedThroughComponent"| G["ex:charlieGripper · saref:Actuator + sosa:Actuator"]
```

The example RDF file repeats the exact `RequestFragileTransport` condition triples from the base dataset for readability. Both ASK queries explicitly traverse `ex:charlie → ex:charlieBody → ex:FragileTransportSignifier → ex:RequestFragileTransport` **before** checking any pre/postconditions. If the signifier–affordance link or the relevant condition link is removed from the merged graph, verification returns `false`. This is a query-dependent check, not an OWL entailment.

`ex:GripperPressureControl demo:realizedThroughComponent ex:charlieGripper` connects one BodyWeb ability to the physical actuator described by SAREF/SOSA. This property belongs to the **experimental domain overlay** and is not an addition to the BodyWeb ontology. The SPARQL ASK precondition check explicitly requires the body to have its transport and gripper-control abilities, expose the matching signifier, and connect the gripper-control ability to the identified actuator.

These repeated assertions are intentional: merging RDF graphs removes duplicate triples, while opening this experimental file on GitHub still shows the BodyWeb relationships in one place.

- `domain-links.ttl`: Charlie's **BodyWeb body, abilities and signifier** integrated with an SAREF/SOSA robotic gripper, factory inspection equipment classified with SAREF4INMA, request parameters, and QUDT values for 20 kg payload and a 15 kg box.
- `state-before.ttl`: box in source, Charlie idle, gripper can reach source, permitted available route.
- `state-after.ttl`: same box in destination and undamaged.
- `queries/check-preconditions.rq`: SPARQL ASK verifies **four** named BodyWeb prerequisites: payload capacity with matching units, reachability through a gripper typed as an actuator, available route, idle agent. The cargo must also be present at the requested source.
- `queries/check-postconditions.rq`: SPARQL ASK first traverses the body–signifier–affordance links, then verifies **two** named BodyWeb outcomes: cargo present in requested destination and undamaged. It additionally checks cargo not asserted in the source snapshot.

## Run

Using the project's existing Python environment:

```bash
python scripts/check_semantic_transport.py
python -m unittest discover -s tests
```

Expected:

```text
PASS — Before: preconditions satisfied (ASK=True)
PASS — Before: postconditions not yet satisfied (ASK=False)
PASS — After: postconditions satisfied (ASK=True)
```

The tests also intentionally change the input graph: cargo exceeds capacity, actuator type is absent, Charlie's gripper-control ability or exposed signifier is absent, the component-to-ability link is absent, route unavailable, Charlie busy, gripper cannot reach source, wrong destination, damaged cargo, and cargo still present at origin. Each must cause the relevant ASK query to be false.

## Interpretation and limitations

**Verifiable** here means **evaluation against explicitly asserted RDF facts by SPARQL ASK**. It does *not* mean that an OWL reasoner executes the transport, discovers a route, or proves the world state independently. The application's snapshot is treated as complete for the checked facts, including the `FILTER NOT EXISTS` check; RDF/OWL use an open-world assumption, so missing facts alone would not prove impossibility in general.

The pre/postcondition **resources remain generic**; verification queries provide an example-specific executable interpretation for four preconditions and two postconditions. This experiment deliberately avoids changing BodyWeb classes, adding a universal rule language, or claiming SHACL/OWL reasoning. A future step could expose these query patterns as SHACL-SPARQL shapes or describe parameter binding in a reusable way.

The files here use demonstration IRIs from `example.org`. They are not intended as persistent production identifiers.
