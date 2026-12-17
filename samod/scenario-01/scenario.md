# Scenario 1 — Receiving goods at the warehouse

A truck arrives at Dock A carrying five boxes of electronic components, each
weighing 15 kg. The boxes are fragile and must be moved from the receiving
dock to Storage Zone B without damage.

Bob is supervising the receiving operation. Before organizing the transfer,
he checks who is currently working in the receiving area. Charlie and David
are nearby, and Bob needs to identify the available workers before deciding
how to distribute the work.

## Competency questions

Expected answers use compact RDF terms; semicolons separate results.

| ID | Question | Expected answer |
|---|---|---|
| Q1 | Which agents have bodies in the receiving area? | `ex:bob`; `ex:charlie`; `ex:david` |
| Q2 | Which of those agents is the supervisor? | `ex:bob` |
| Q3 | Which workspace received the new goods? | `ex:DockA` |

These questions are implemented in [queries](queries/) and checked against
[expected-results](expected-results/). Their answers come from the consolidated
SAMOD dataset, **not** the Docker experiment's smaller executable dataset with Bob, Charlie and David.

## Glossary

| Term | Meaning |
|---|---|
| `hmas:Agent` | Autonomous agent |
| `hmas:Workspace` | Container of Web resources and bodies |
| `hmas:Artifact` | Artifact in the HMAS environment |
| `td:Thing` | Web-described physical or virtual thing |
| `bw:Body` | Agent's Web embodiment, linked to the agent by `bw:hasBody` |

See [conceptual diagram](diagram.md).
