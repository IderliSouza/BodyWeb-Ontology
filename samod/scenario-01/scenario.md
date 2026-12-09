# Warehouse observation

A truck arrives at Dock A of an industrial logistics company carrying five boxes containing electronic components intended for storage. After parking in the receiving area, the unloading process begins, and the goods need to be transported to Storage Zone B.

Bob, the warehouse supervisor, is located in the receiving area and receives a request to organize the transportation of the newly arrived goods. His responsibility is to ensure that the products are delivered to the appropriate location while avoiding delays in other warehouse activities.

In addition to Bob, the warehouse has two other agents, Charlie and David, who are also located in the receiving area. By observing the bodies present in this location, the agents can identify one another and determine where they are located.

Before organizing the transportation of the goods, Bob needs to identify which agents are present in the receiving area and, consequently, which agents he can interact with.

## Competency questions

| ID | Question | Expected answer |
|---|---|---|
| Q1 | Which agents are located in the receiving area? | `ex:bob`; `ex:charlie`; `ex:david` |
| Q2 | Who is the supervisor agent in the receiving area? | `ex:bob` |
| Q3 | Which warehouse location received the new goods? | `ex:DockA` |

## Glossary and recommendations

This document translates the glossary and modeling recommendation in *Aplicação Cenário SAMOD*, Scenario 1 (pp. 2–3). It preserves the original concept selection. See [the conceptual diagram](diagram.md).

## Glossary

| Term | Source | Meaning in the scenario |
|---|---|---|
| `hmas:Agent` | HMAS Core | An entity capable of autonomous behavior. |
| `hmas:Artifact` | HMAS Core | A resource that agents can construct, share, and use to support their activities. |
| `hmas:Workspace` | HMAS Core | A logical environment organizing and containing resources, such as agents and artifacts. |
| `td:Thing` | WoT Thing Description | A physical or virtual entity described on the Web through a Thing Description. |
| `bw:Body` | BodyWeb | An agent's embodiment on the Web, used to support its perception of and interaction with the environment. |

**Observation from the source:** the body is what observes.

## Modeling recommendation

1. The term **Body** should represent the body associated with an **Agent**, allowing the description of its capabilities and possibilities for interaction with the environment on the Web.

## Notes on correspondence

The source diagram shows an agent associated with a body, a body as a subclass of Thing and Artifact, and a Workspace relationship. The accompanying dataset represents workspace containment with `hmas:contains` from the Workspace to the Body; the diagram in the source uses `hmas:isContainedIn` in the reverse direction. This document does not assert that they are equivalent.

## Conceptual diagram

See [conceptual diagram](diagram.md).
