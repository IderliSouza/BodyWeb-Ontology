# Analysing agents

After identifying the arrival of a shipment of five boxes containing electronic components at Dock A, Bob, the warehouse supervisor, needs to organize the transportation of the received goods to Storage Zone B.

Each box weighs approximately 15 kg and contains components that are sensitive to impacts and sudden movements. During transportation, it is necessary to prevent damage to the goods and comply with the warehouse's movement restrictions.

To organize the transportation, Bob examines the agents present in the warehouse, seeking to identify which ones can move the boxes, how much weight they can carry, what equipment they have, and their current operating conditions.

The agents provide information about their operation and different means of communication. Bob needs to determine whether he can understand this information and submit a transportation request. He must also verify whether the agents are in suitable conditions to perform the task and whether they can access the pickup and storage locations.

During this analysis, Bob identifies two agents, Charlie and David. Both can transport boxes weighing up to 20 kg, but they operate differently within the warehouse.

Charlie specializes in transporting fragile goods, as he can adjust the pressure applied by his gripper and control his speed to prevent damage to the products. David, on the other hand, specializes in the rapid transportation of goods, prioritizing routes that reduce travel time.

Charlie indicates that he can receive transportation requests from warehouse supervisors and that he can also perform transportation tasks jointly with other robots capable of assisting in carrying the goods.

To perform the transportation, Charlie establishes certain conditions: the boxes must be within reach of his gripper, their weight must not exceed his carrying capacity, and an available route must exist between the pickup and storage locations. Additionally, Charlie may reject a request if he is already engaged in another higher-priority activity.

Therefore, Bob needs to identify which robot can meet the requirements of the operation, considering their capabilities, the conditions established for performing the transportation, and the possibility of achieving the desired outcome: all five boxes of electronic components stored in Storage Zone B without damage.

## Modeling scope

Dock A, Storage Zone B and the five electronic-component boxes belong to Bob's **concrete transport request**, not to the reusable affordances exposed by Charlie. The preconditions now concern the carrying capacity of the executing body, the goods' reachability, an available route between source and destination workspaces, task priority, and cooperation when relevant. The postconditions describe goods transferred between the requested workspaces without damage. These conditions are currently descriptive RDF resources, not executable predicates with dynamically bound parameters.

## Competency questions

| ID | Question | Expected answer |
|---|---|---|
| Q1 | Which agents does Bob identify in the warehouse? | `ex:charlie`; `ex:david` |
| Q2 | What can each observed agent do? | `ex:charlie`, `ex:TransportUpTo20kg`; `ex:charlie`, `ex:GripperPressureControl`; `ex:charlie`, `ex:TransportSpeedControl`; `ex:david`, `ex:TransportUpTo20kg`; `ex:david`, `ex:FastRoutePlanning`; `ex:david`, `ex:CarryingAbility` |
| Q3 | What possibilities for action does each agent announce to the other warehouse agents? | `ex:charlie`, `ex:FragileTransportSignifier`; `ex:david`, `ex:FastTransportSignifier` |
| Q4 | Which abilities are desirable for agents interested in the fragile goods transport operations announced by Charlie? | `ex:LogisticSupervisionAbility`; `ex:CarryingAbility` |
| Q5 | In which situations are these operations relevant? | `ex:FragileGoodsAwaitingTransport` |
| Q6 | How can other agents participate in fragile goods transport with Charlie? | `ex:RequestFragileTransport`; `ex:JointFragileTransport` |
| Q7 | What conditions does Charlie establish for accepting and performing fragile goods transport? | `ex:LoadWithinCarryingCapacity`; `ex:GoodsWithinGripperReach`; `ex:RouteBetweenWorkspacesAvailable`; `ex:NoConflictingHigherPriorityTask`; `ex:CooperatingAgentAvailable` |
| Q8 | What situations are expected after completion of the fragile goods transport operations? | `ex:GoodsTransferredBetweenWorkspaces`; `ex:GoodsRemainUndamaged` |
| Q9 | Which of Bob's abilities are recommended for interacting with Charlie? | `ex:LogisticSupervisionAbility` |

## Glossary and recommendations

Translated from the glossary and the **Decisão** section of *Aplicação Cenário SAMOD*, Scenario 2 (pp. 6–8). See [the conceptual diagram](diagram.md).

## Glossary

| Term | Meaning in the source scenario | Proposed origin in source |
|---|---|---|
| Agent | Autonomous entity able to observe other agents, deliberate, and perform behaviors through its body | HMAS |
| Body | Entity through which an agent's characteristics, abilities, and possibilities for action are manifested on the Web | BodyWeb, as an abstraction of TD, Artifact and ResourceProfile |
| Signifier | Perceptible element associated with the body that signals a possibility for interaction or behavior | HMAS |
| Ability | An ability an agent possesses to perform a given behavior | HMAS Interaction |
| Recommended Ability | An ability recommended to the observing agent to interpret or use a signifier | HMAS Interaction |
| Interaction Affordance | A possibility for interaction with an observed agent's body, such as requesting transport | WoT TD |
| RecommendedContext | Conditions concerning agents and their environment that help evaluate the relevance of a signifier | HMAS Interaction |
| Precondition | Conditions expressed by the agent for the use of an interaction affordance | BodyWeb |
| Postcondition | State expected after performing an interaction affordance | Lemée et al. (2024) |
| Workspace | Logical container for resources, such as agents, artifacts, and other workspaces | HMAS |

**Terminology note:** “Recommended Ability” is a role played by an `Ability` through the `bw:recommendsAbility` relation in the current ontology, not a separate declared class. Likewise, “HMAS Interaction” in the table records the source document's attribution; the current RDF declares `bw:Ability` and `bw:RecommendedContext` locally. The source's proposed origins should not be read as claims of formal `owl:imports`.

## Recorded modeling decision: Body

The source explicitly proposes defining `Body` as a specialization of `td:Thing`, `hmas:Artifact`, and `hmas:ResourceProfile`. This captures both operational and informational aspects of a Web body:

- **Thing:** interfaces for interacting with the body;
- **Artifact:** a resource of the environment through which an agent may act;
- **ResourceProfile:** semantic exposure of the signifiers of the body itself.

This allows direct reuse of `hmas:exposesSignifier`, following the signifier-exposure approach attributed in the source to Vachtsevanou et al., without a separate intermediate entity to describe the body. Under this modeling choice, its semantic description is treated as a constitutive part of the Web-body abstraction.

## Recommendations reflected by the model

The diagram and dataset organize the source's terms as follows:

1. Associate the agent with its body; expose the body's abilities and signifiers.
2. Associate signifiers with recommended abilities and recommended contexts.
3. Associate a signifier with the interaction affordances it indicates.
4. Use signifier-recommended abilities to assess interaction relevance; these are not mandatory affordance requirements.
5. Express preconditions and postconditions of interactions.

These five points are **a structured reading of the source diagram**, not an additional numbered recommendations section from the PDF. Conditions are represented as descriptions, not executable checks. The ontology file contains no OWL cardinality restrictions, even where the source figure visually indicates multiplicities.

## Conceptual diagram

See [conceptual diagram](diagram.md).
