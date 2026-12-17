# Scenario 2 — Analysing agents (revised SAMOD specification)

Bob, a logistics supervisor, wants to transport five fragile boxes (15 kg
each) from Dock A to storage Zone B without damage. Bob first discovers the
bodies in the receiving area, then examines their components, abilities and signifiers.
Charlie's body exposes a signifier for fragile-goods transport,
while David's body exposes a signifier for fast transport.
These cues signal distinct transport possibilities, respectively. These signifiers help Bob identify the observable agents'
interaction possibilities. They do not establish that either agent has accepted
a task or performed an interaction.

Charlie's body exposes `FragileTransportSignifier` (fragile transport), which recommends the
`LogisticSupervisionAbility` and `CarryingAbility` to an observer. The
`FragileGoodsAwaitingTransport` SHACL shape specifies when the signifier is
relevant. The signifier signals **two observable affordances**:
`TransportFragileGoods` and `CooperativeFragileTransport`. Neither is
a directly invocable WoT `td:ActionAffordance`. In the consolidated dataset,
the same signifier also signals the separate `SendMessageToCharlie`
interaction affordance introduced in [Scenario 3](../scenario-03/scenario.md).
BodyWeb preconditions and postconditions apply only to observable affordances.

Charlie advertises three different kinds of body components in the consolidated RDF:
a SOSA actuator (precision gripper), a WoT Thing/SOSA sensor (camera module),
and a plain body component (motorized wheels). David advertises a wheel-drive
component typed as a WoT Thing. Component membership does not entail an ability
or a signifier. Bob can inspect gripper reach and position and compare them
with the cargo's coordinates in the same DockA frame. The 2D coordinates are
illustrative static observations, not live kinematics or an actual WoT API.

Transport preconditions include capacity, gripper reach, route availability,
and no higher-priority conflict. The cooperative variant additionally requires
a willing collaborator. The postconditions describe cargo reaching its chosen
destination undamaged. The destination is a parameter in Bob's task; it is not
hard-coded into Charlie's reusable affordance description.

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
compatibility. The running example checks SHACL context and 15 kg versus
20 kg capacity, but does **not** implement the cooperative affordance,
route, reachability or priority constraints from the full SAMOD scenario.
It uses demo-specific localhost IRIs rather than the static SAMOD namespace.

See [conceptual diagram](diagram.md) and
[modeling decisions](../../docs/modeling-decisions.md).
