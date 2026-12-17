# Scenario 2 — Assessing workers for fragile-goods transport

After learning that a shipment of five boxes containing electronic components
has arrived at Dock A, Bob, the warehouse supervisor, needs to organize the
transport of the received goods to Storage Zone B.

Each box weighs approximately 15 kg and contains components that are sensitive
to impacts and sudden movements. During transport, the goods must be protected
from damage, and the warehouse's circulation restrictions must be respected.

To organize the operation, Bob checks which agents are present in the receiving
area. He wants to find out which of them can move the boxes, how much weight
they can carry, what equipment they have, and whether their current circumstances
allow them to take on the job.

The agents make information about their capabilities, equipment, operating
conditions, and available ways of receiving requests accessible to others.
Bob needs to determine whether he can interpret that information and reach an
agent to request the transport. He must also consider whether the agents
are able to collect the boxes at Dock A and deliver them to Storage Zone B.

During this inspection, Bob identifies two agents, Charlie and David.
Both are capable of carrying loads of up to 20 kg, but they are suited to
different kinds of warehouse work.

Charlie specializes in handling fragile goods. He can regulate the pressure
of his gripper and control his travel speed to reduce the risk of damaging
sensitive cargo. His equipment includes a precision gripper, motorized wheels,
and a camera. David, in contrast, is specialized in moving goods quickly and
planning routes that reduce travel time. He has his own wheel-drive equipment.

Bob does not assess the agents solely by their general carrying capacity.
He also looks at the individual equipment that may be needed for this job.
For example, he identifies Charlie's gripper and checks the information
available about its position and maximum reach. By comparing these details
with the position of the boxes, Bob can assess whether the load is within
reach before considering a collection attempt. Equipment information and
general transport capabilities therefore provide different, complementary
parts of his assessment.

Charlie indicates that he can receive transport requests from warehouse
supervisors. He may also carry out fragile-goods transport together with
other robots able to assist with loading and handling. These possibilities
help Bob decide how to organize the work, but do not mean that Charlie has
already accepted an assignment or begun transporting the boxes.

Charlie also establishes conditions for carrying out the transport. The boxes
must be within his gripper's reach, the weight of each load must not exceed
his carrying capacity, and an available route must connect the collection
point to the storage area. Charlie may decline a request if he is already
committed to another task with higher priority. For a joint operation,
another suitable robot must be available and willing to cooperate.

Bob must therefore decide which robot best meets the needs of the shipment,
taking into account what each can do, the equipment and conditions required
for the work, and the intended result: all five boxes of electronic
components stored in Storage Zone B without damage.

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
