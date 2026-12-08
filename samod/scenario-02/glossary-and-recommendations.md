# Scenario 2 — Glossary, terminology, and modeling decision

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
4. Represent abilities required to participate in each interaction affordance.
5. Express preconditions and postconditions of interactions.

These five points are **a structured reading of the source diagram**, not an additional numbered recommendations section from the PDF. Conditions are represented as descriptions, not executable checks. The ontology file contains no OWL cardinality restrictions, even where the source figure visually indicates multiplicities.
