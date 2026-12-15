# Scenario 3 — Requesting transport through a message

After observing the receiving area (Scenario 1) and analysing the available
agents (Scenario 2), Bob identifies Charlie as a suitable candidate to load
and transport the five fragile boxes (15 kg each) from Dock A to Zone B
without damage. Bob wants to request the task rather than directly operate
Charlie's body.

Bob follows Charlie's body description to the exposed
`FragileTransportSignifier`. Alongside the observable transport affordances,
the signifier indicates `SendMessageToCharlie`, a WoT
`td:ActionAffordance` (a specialization of `td:InteractionAffordance`).
Its form specifies an invocation target and its input schema accepts a
JSON string. Bob submits a message such as:

> Please load the five fragile boxes at Dock A and transport them to Zone B
> without damage.

Submitting a message is the direct interaction; loading and transporting
the goods is a separate observable behavior that Charlie may decide to
perform. The interaction does not imply acceptance, commitment, or
successful transport. Its input schema describes the message representation,
not the preconditions of the transport. BodyWeb preconditions and
postconditions remain exclusively on observable affordances.

The consolidated RDF dataset also describes separate message actions on Bob's
and David's bodies, so messages can be addressed independently to each agent.
The example.org form targets are illustrative, not deployed services. For
an HTTP binding, the WoT default for invokeaction is POST; the example
message is a JSON string in the request body.

## Competency question

| ID | Question | Expected answer |
|---|---|---|
| Q1 | How can Bob discover, through Charlie's body and its signifier, the interaction affordance that allows him to send a loading request, and what is its class, invocation target and input type? | `ex:FragileTransportSignifier` → `ex:SendMessageToCharlie` (`td:ActionAffordance`, a `td:InteractionAffordance`); target `https://example.org/warehouse/charlie/messages`; input `jsonschema:StringSchema` |

See [SPARQL query](queries/q01.rq) and [expected result](expected-results/q01.json).

## Glossary

| Term | RDF class or property | Interpretation |
|---|---|---|
| Interaction affordance | `td:InteractionAffordance` | Direct interaction with a body |
| Action affordance | `td:ActionAffordance` | Invocable operation, here submitting a message |
| Action exposure | `td:hasActionAffordance` | Links a Thing (body) to its action |
| Form | `td:hasForm`, `hctl:Form` | How and where to invoke the action |
| Target / operation | `hctl:hasTarget`, `hctl:hasOperationType` | Destination and invocation semantics |
| Input schema | `td:hasInputSchema`, `jsonschema:StringSchema` | Message representation, not a BodyWeb condition |

These classes and properties are reused from the [W3C WoT TD ontology](https://www.w3.org/2019/wot/td),
[Hypermedia Controls ontology](https://www.w3.org/2019/wot/hypermedia) and
[JSON Schema ontology](https://www.w3.org/2019/wot/json-schema).
No new BodyWeb class or property is required.

## Relationship to the experiment

The current JaCaMo demo sends a local Jason achievement message after
discovering and selecting Charlie. That message activates a goal but
does not execute transport. The static scenario describes the equivalent
request as a discoverable Web interaction; the Docker demo does not yet
publish or implement the proposed HTTP message forms. The query validates
discovery in RDF, not message delivery.

See [conceptual diagram](diagram.md).
