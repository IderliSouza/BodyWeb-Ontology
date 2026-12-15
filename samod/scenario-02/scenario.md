# Scenario 2 — Analysing agents (revised SAMOD specification)

Bob, a logistics supervisor, wants to transport five fragile boxes (15 kg
each) from Dock A to storage Zone B without damage. Bob first discovers the
bodies in the receiving area, then examines their abilities and signifiers.
Charlie advertises transportation of fragile goods; David advertises
high-speed goods handling. A signifier tells Bob what an agent's body can
potentially do, not that the other agent has already accepted a task.

Charlie's body exposes `FragileTransportSignifier`, which recommends the
`LogisticSupervisionAbility` and `CarryingAbility` to an observer. The
`FragileGoodsAwaitingTransport` SHACL shape specifies when the signifier is
relevant. The signifier indicates **two observable affordances**:
`TransportFragileGoods` and `CooperativeFragileTransport`. Neither is
a directly invocable WoT `td:ActionAffordance`. In the consolidated dataset,
the same signifier also signifies the separate `SendMessageToCharlie`
interaction affordance introduced in [Scenario 3](../scenario-03/scenario.md).
BodyWeb preconditions and postconditions apply only to observable affordances.

Transport preconditions include capacity, gripper reach, route availability,
and no higher-priority conflict. The cooperative variant additionally requires
a willing collaborator. The postconditions describe cargo reaching its chosen
destination undamaged. The destination is a parameter in Bob's task; it is not
hard-coded into Charlie's reusable affordance description.

## Competency questions

| ID | Question | Expected answer |
|---|---|---|
| Q1 | Which other agents are in Bob's receiving area? | `ex:charlie`, `ex:david` |
| Q2 | Which abilities are exposed by each observed body? | Charlie: TransportUpTo20kg, GripperPressureControl, TransportSpeedControl; David: TransportUpTo20kg, FastRoutePlanning, CarryingAbility |
| Q3 | Which signifiers do the observed bodies expose? | Charlie: FragileTransportSignifier; David: FastTransportSignifier |
| Q4 | Which observer abilities are recommended by Charlie's fragile signifier? | LogisticSupervisionAbility, CarryingAbility |
| Q5 | Which context is recommended by that signifier? | FragileGoodsAwaitingTransport (SHACL NodeShape) |
| Q6 | Which **observable affordances** does Charlie announce? | TransportFragileGoods, CooperativeFragileTransport |
| Q7 | What preconditions are linked to these affordances? | LoadWithinCarryingCapacity, GoodsWithinGripperReach, RouteBetweenWorkspacesAvailable, NoConflictingHigherPriorityTask, CooperatingAgentAvailable |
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
| Signifier | `hmas:Signifier` | Semantic indication of an affordance |
| Recommended ability | `bw:recommendsAbility` | Suggested observer capability |
| Recommended context | `bw:RecommendedContext`, `sh:NodeShape` | Conditions making a signifier relevant |
| Observable affordance | `bw:ObservableAffordance` | Advertised behavior/effect, not an HTTP endpoint |
| Web interaction | `td:InteractionAffordance` | Direct Web interaction when implemented |
| Precondition | `bw:Precondition`, `sh:NodeShape` | Requirements for a behavior |
| Postcondition | `bw:Postcondition`, `sh:NodeShape` | Expected state following a behavior |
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
