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

- `domain-links.ttl`: robot gripper classified with SAREF/SOSA, the factory inspection station classified with SAREF4INMA, request, 20 kg payload and 15 kg box via QUDT.
- `state-before.ttl`: box in source, Charlie idle, gripper can reach source, permitted available route.
- `state-after.ttl`: same box in destination and undamaged.
- `queries/check-preconditions.rq`: SPARQL ASK verifies **four** named BodyWeb prerequisites: payload capacity with matching units, reachability through a gripper typed as an actuator, available route, idle agent. The cargo must also be present at the requested source.
- `queries/check-postconditions.rq`: SPARQL ASK verifies **two** named BodyWeb outcomes: cargo present in requested destination and undamaged. It additionally checks cargo not asserted in the source snapshot.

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

The tests also intentionally change the input graph: cargo exceeds capacity, actuator type is absent, route unavailable, Charlie busy, gripper cannot reach source, wrong destination, damaged cargo, and cargo still present at origin. Each must cause the relevant ASK query to be false.

## Interpretation and limitations

**Verifiable** here means **evaluation against explicitly asserted RDF facts by SPARQL ASK**. It does *not* mean that an OWL reasoner executes the transport, discovers a route, or proves the world state independently. The application's snapshot is treated as complete for the checked facts, including the `FILTER NOT EXISTS` check; RDF/OWL use an open-world assumption, so missing facts alone would not prove impossibility in general.

The pre/postcondition **resources remain generic**; verification queries provide an example-specific executable interpretation for four preconditions and two postconditions. This experiment deliberately avoids changing BodyWeb classes, adding a universal rule language, or claiming SHACL/OWL reasoning. A future step could expose these query patterns as SHACL-SPARQL shapes or describe parameter binding in a reusable way.

The files here use demonstration IRIs from `example.org`. They are not intended as persistent production identifiers.
