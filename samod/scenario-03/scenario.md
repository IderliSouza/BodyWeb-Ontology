# Scenario 3 — Requesting transport through a message

The five fragile boxes are still waiting at Dock A and need to be moved
to Zone B. Bob, the logistics supervisor, has identified Charlie as a
suitable agent for the task because of his ability to handle fragile goods.

Bob needs to coordinate the transport with Charlie. When observing Charlie's
body, Bob notices that, in addition to indicating his ability to transport
fragile goods, Charlie provides a means of receiving messages.

Bob uses this means of communication to send Charlie a request:

> Please load the five fragile boxes at Dock A and transport them to Zone B
> without damaging them.

Upon receiving the request, Charlie evaluates whether he is able to carry
out the task, considering the weight of the boxes, the availability of the
route and his other ongoing activities. Charlie may accept or decline the
request. Sending the message does not mean that the boxes have been transported.

## Competency question

| ID | Question | Expected answer |
|---|---|---|
| Q1 | What means of interaction does Charlie's body indicate for Bob to send a loading request, and how can Bob use it? | `ex:FragileTransportSignifier` → `ex:SendMessageToCharlie` (`td:ActionAffordance`, a `td:InteractionAffordance`); target `https://example.org/warehouse/charlie/messages`; input `jsonschema:StringSchema` |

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
discovery in RDF, not message delivery. The illustrative forms describe\nseparate message actions for Bob, Charlie and David; for HTTP invocation,\nthe example uses a JSON string and the WoT default POST method.

See [conceptual diagram](diagram.md).
