# Scenario 3 — Sending the transport request

After checking the available workers, Bob chooses Charlie to handle the
fragile shipment. He needs to pass on a clear instruction: collect the five
boxes of electronic components from Dock A, move them to Storage Zone B, and
avoid damaging them during handling and transport.

Rather than operating Charlie's equipment himself, Bob looks for a way to
contact Charlie and sends the request. The message communicates the task,
but sending it does not by itself confirm that Charlie has accepted the work
or that the boxes have been delivered.

The request reads:

> Please load the five fragile boxes at Dock A and transport them to Zone B
> without damaging them.

## Competency question

The expected answer is shown as one result row, following the `SELECT` variable order. The endpoint is a string literal, not an RDF resource IRI.

| ID | Question | Expected answer |
|---|---|---|
| Q1 | What means of interaction does Charlie's body indicate for Bob to send a loading request, and how can Bob use it? | (`ex:FragileTransportSignifier`, `ex:SendMessageToCharlie`, `td:ActionAffordance`, `"https://example.org/warehouse/charlie/messages"`, `jsonschema:StringSchema`) |

See [SPARQL query](queries/q01.rq) and [expected result](expected-results/q01.json).

## Glossary

| Term | RDF class or property | Interpretation |
|---|---|---|
| Interaction affordance | `td:InteractionAffordance` | Interaction possibility for an observer with the body |
| Action affordance | `td:ActionAffordance` | Invocable operation, here submitting a message |
| Action exposure | `td:hasActionAffordance` | Links a Thing (body) to its action |
| Form | `td:hasForm`, `hctl:Form` | How and where to invoke the action |
| Target / operation | `hctl:hasTarget`, `hctl:hasOperationType` | Destination and invocation semantics |
| Input schema | `td:hasInputSchema`, `jsonschema:StringSchema` | Message representation, not a BodyWeb condition |

These classes and properties are reused from the [W3C WoT TD ontology](https://www.w3.org/2019/wot/td),
[Hypermedia Controls ontology](https://www.w3.org/2019/wot/hypermedia) and
[JSON Schema ontology](https://www.w3.org/2019/wot/json-schema).
No new BodyWeb class or property is required.


See [conceptual diagram](diagram.md).
