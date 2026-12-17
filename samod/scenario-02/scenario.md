# Scenario 2 — Analysing agents (revised SAMOD specification)

Bob, a logistics supervisor, wants to transport five fragile boxes (15 kg
each) from Dock A to storage Zone B without damage. Bob first discovers the
bodies in the receiving area, then examines their abilities and signifiers.
Charlie's body exposes a signifier communicating a precision robotic arm,
while David's body exposes a signifier communicating high-speed motorized wheels.
These body-associated cues signal careful and fast transport possibilities,
respectively. These signifiers help Bob identify the observable agents'
interaction possibilities. They do not establish that either agent has accepted
a task or performed an interaction.

Charlie's body exposes `PrecisionArmSignifier` (precision robotic arm), which recommends the
`LogisticSupervisionAbility` and `CarryingAbility` to an observer. The
`FragileGoodsAwaitingTransport` SHACL shape specifies when the signifier is
relevant. The signifier signals **two observable affordances**:
`CarefulTransport` and `CooperativeFragileTransport`. Neither is
a directly invocable WoT `td:ActionAffordance`. In the consolidated dataset,
the same signifier also signals the separate `SendMessageToCharlie`
interaction affordance introduced in [Scenario 3](../scenario-03/scenario.md).
BodyWeb preconditions and postconditions apply only to observable affordances.

Transport preconditions include capacity, gripper reach, route availability,
and explicit route evidence. The cooperative variant additionally requires
a willing collaborator. The postconditions describe cargo reaching its chosen
destination undamaged. The destination is a parameter in Bob's task; it is not
hard-coded into Charlie's reusable affordance description.

## Competency questions

| ID | Question | Expected answer |
|---|---|---|
| Q1 | Which other agents are in Bob's receiving area? | `ex:charlie`, `ex:david` |
| Q2 | Which abilities are exposed by each observed body? | Charlie: TransportUpTo20kg, GripperPressureControl, TransportSpeedControl; David: TransportUpTo20kg, FastRoutePlanning, CarryingAbility |
| Q3 | Which signifiers do the observed bodies expose? | Charlie: PrecisionArmSignifier (precision robotic arm); David: FastWheelsSignifier (high-speed motorized wheels) |
| Q4 | Which observer abilities are recommended by Charlie's precision-arm signifier? | LogisticSupervisionAbility, CarryingAbility |
| Q5 | Which context is recommended by that signifier? | FragileGoodsAwaitingTransport (SHACL NodeShape) |
| Q6 | Which **observable affordances** are signaled by Charlie's precision-arm signifier? | CarefulTransport, CooperativeFragileTransport |
| Q7 | What preconditions are linked to these affordances? | LoadWithinCarryingCapacity, GoodsWithinGripperReach, RouteBetweenWorkspacesAvailable, CooperatingAgentAvailable |
| Q8 | What postconditions are expected? | GoodsTransferredBetweenWorkspaces, GoodsRemainUndamaged |
| Q9 | Which abilities of Bob are recommended by Charlie's signifier? | LogisticSupervisionAbility |

Queries are in [queries](queries/) and their expected JSON bindings in
[expected-results](expected-results/). These nine queries, Scenario 1's three queries, and Scenario 3's
communication query form the 13-query suite.

## Glossary

| Term | RDF class or property | Interpretation |
|---|---|---|
| Agent | `hmas:Agent` | Autonomous decision-maker |
| Body | `bw:Body` | Agent's embodied Web presence (not the agent itself) |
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
node; route and reachability require observations or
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
reachability constraints from the full SAMOD scenario. The experiment now
verifies an explicit route link in the DockA workspace RDF, without inferring
traversability from workspace containment. Gripper reach remains unverified
because geometric coordinates and gripper reach data are not published.
It uses demo-specific localhost IRIs rather than the static SAMOD namespace.

See [conceptual diagram](diagram.md) and
[modeling decisions](../../docs/modeling-decisions.md).
