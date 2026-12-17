# Scenario 1 — Warehouse observation

A truck arrives at Dock A with five fragile electronic-component boxes,
approximately 15 kg per box. The shipment must reach Storage Zone B.
Bob supervises logistics in the receiving area, alongside Charlie and David.
Before arranging transport, Bob observes the bodies in this workspace.

In BodyWeb, the bodies are the Web resources that expose abilities and
signifiers; their associated autonomous agents are found via `bw:hasBody`.
Workspace containment is expressed with `hmas:contains`.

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
