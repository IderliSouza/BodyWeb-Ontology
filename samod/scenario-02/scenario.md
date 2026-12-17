# Scenario 2 — Choosing a worker for fragile-goods transport

Following the delivery at Dock A, Bob must arrange for five fragile boxes of
electronic components, each weighing 15 kg, to reach Storage Zone B safely.
Charlie and David are both available for warehouse transport, but they have
different equipment and strengths.

Bob reviews what each worker can carry, the equipment they have, and the kinds
of transport jobs they are suited to. Charlie has a precision gripper, wheels
and a camera, while David has equipment geared toward fast movement. Bob
checks the gripper's reach and the boxes' position, along with load limits,
the availability of a suitable route, and any competing assignments. Some
jobs may also require another worker to help.

Bob compares the candidates with the needs of this delivery: the boxes must
arrive in Zone B without damage. Based on the available information, he
identifies the worker best suited to handle the fragile shipment. Making this
choice does not mean the boxes have already been moved or that the selected
worker has accepted the assignment.

## Competency questions

The questions follow Bob's assessment workflow: discover candidate agents; inspect body abilities and components; inspect gripper geometry; discover signifiers and recommended observer abilities; assess the recommended context and observable affordances; then examine preconditions and postconditions. This is a conceptual order of evidence gathering, not a claim that the Java evaluator executes each SPARQL query in sequence.

Expected answers use prefixed RDF terms. For queries with multiple projected variables, each parenthesized group is one result row in the same variable order as the SPARQL `SELECT`; semicolons separate rows. Literals retain their RDF datatypes.

| ID | Question | Expected answer |
|---|---|---|
| Q1 | Which other agents are in Bob's receiving area? | `ex:charlie`; `ex:david` |
| Q2 | Which abilities are exposed by each observed body? | (`ex:charlie`, `ex:TransportUpTo20kg`); (`ex:charlie`, `ex:GripperPressureControl`); (`ex:charlie`, `ex:TransportSpeedControl`); (`ex:david`, `ex:TransportUpTo20kg`); (`ex:david`, `ex:FastRoutePlanning`); (`ex:david`, `ex:CarryingAbility`) |
| Q3 | Which components belong to Charlie's body? | `ex:cameraModule`; `ex:motorizedWheels`; `ex:precisionGripper` |
| Q4 | Which gripper measurements are available to assess reach? | (`ex:precisionGripper`, `ex:DockA`, `"0.0"^^xsd:decimal`, `"0.0"^^xsd:decimal`, `"1.5"^^xsd:decimal`) |
| Q5 | Which signifiers do the observed bodies expose? | (`ex:charlie`, `ex:FragileTransportSignifier`); (`ex:david`, `ex:FastTransportSignifier`) |
| Q6 | Which observer abilities are recommended by Charlie's fragile-transport signifier? | `ex:LogisticSupervisionAbility`; `ex:CarryingAbility` |
| Q7 | Which abilities of Bob are recommended by Charlie's signifier? | `ex:LogisticSupervisionAbility` |
| Q8 | Which context is recommended by that signifier? | `ex:FragileGoodsAwaitingTransport` |
| Q9 | Which **observable affordances** are signaled by Charlie's fragile-transport signifier? | `ex:TransportFragileGoods`; `ex:CooperativeFragileTransport` |
| Q10 | What preconditions are linked to these affordances? | `ex:LoadWithinCarryingCapacity`; `ex:GoodsWithinGripperReach`; `ex:RouteBetweenWorkspacesAvailable`; `ex:NoConflictingHigherPriorityTask`; `ex:CooperatingAgentAvailable` |
| Q11 | What postconditions are expected? | `ex:GoodsTransferredBetweenWorkspaces`; `ex:GoodsRemainUndamaged` |

Queries are in [queries](queries/) and their expected JSON bindings in
[expected-results](expected-results/). These eleven queries, Scenario 1's three queries, and Scenario 3's
communication query form the 15-query suite.

## Glossary

| Term | RDF class or property | Interpretation |
|---|---|---|
| Agent | `hmas:Agent` | Autonomous decision-maker |
| Body | `bw:Body` | Agent's embodied Web presence (not the agent itself) |
| Body component | `bw:BodyComponent`, `bw:hasComponent` | Discoverable part of a body, optionally also a SOSA element or a WoT Thing |
| Ability | `bw:Ability` | Capability belonging to a body |
| Signifier | `hmas:Signifier` | Perceptible cue that signals an interaction possibility to an observing agent |
| Recommended ability | `bw:recommendsAbility` | Suggested observer capability |
| Recommended context | `bw:RecommendedContext`, `sh:NodeShape` | Conditions making a signifier relevant |
| Observable affordance | `bw:ObservableAffordance` | Interaction possibility of the observable agent with its environment, identifiable through its body's signifiers, not directly invocable by the observer through that body |
| Web interaction | `td:InteractionAffordance` | Interaction possibility for an observer with the body, described through a WoT interface |
| Precondition | `bw:Precondition`, `sh:NodeShape` | Conditions to be checked before realizing an interaction represented by an observable affordance |
| Postcondition | `bw:Postcondition`, `sh:NodeShape` | Expected state after successful realization of an interaction represented by an observable affordance |
| Workspace | `hmas:Workspace` | Container of Web bodies or resources |

## How to interpret SHACL

The updated warehouse dataset specifies the constraints as SHACL Core shapes.
A caller can evaluate the context directly against the cargo data. For capacity,
the evaluator must copy/normalize QUDT values into a local assessment focus
node; route, reachability, availability, and priority require observations or
task-specific values. Stating a shape in RDF does **not** imply that it has been
validated or that any action happened.

## Relationship to the executable experiment

The Docker integration under
[`experiments/jacamo-yggdrasil`](../../experiments/jacamo-yggdrasil/)
is a deliberately **minimal executable subset** with the same agents as
SAMOD: Bob, Charlie and David. All three publish their own RDF bodies to
Yggdrasil. Bob excludes his supervisor body from collaborator evaluation
and finds Charlie compatible with his objective; David fails goal
compatibility. The running example evaluates context, 15 kg versus 20 kg capacity, and
simulated gripper reach in a shared coordinate frame, but does **not** implement
the cooperative interaction, route-availability or priority checks from the
full SAMOD scenario.
It uses demo-specific localhost IRIs rather than the static SAMOD namespace.

See [conceptual diagram](diagram.md) and
[modeling decisions](../../docs/modeling-decisions.md).
