# Scenario 3 — Requesting loading and transport via a message

```mermaid
flowchart TD
    Bob["ex:bob (hmas:Agent)"]
    Charlie["ex:charlie (hmas:Agent)"]
    Body["ex:charlieBody (bw:Body)"]
    Sig["ex:FragileTransportSignifier (hmas:Signifier)"]
    Message["ex:SendMessageToCharlie (td:ActionAffordance)"]
    Form["hctl:Form — Charlie's message endpoint"]
    Input["jsonschema:StringSchema"]
    Transport["ex:TransportFragileGoods (bw:ObservableAffordance)"]
    Pre["bw:Precondition"]
    Post["bw:Postcondition"]

    Charlie -->|bw:hasBody| Body
    Bob -.->|discovers| Body
    Body -->|hmas:exposesSignifier| Sig
    Body -->|td:hasActionAffordance| Message
    Sig -->|bw:signifies| Message
    Sig -->|bw:signifies| Transport
    Message -->|td:hasForm| Form
    Message -->|td:hasInputSchema| Input
    Bob -.->|requests loading and transport| Form
    Transport -->|bw:hasPrecondition| Pre
    Transport -->|bw:hasPostcondition| Post
    Charlie -.->|may decide to realize the interaction| Transport
```

Solid edges are RDF relationships (conditions are shown by their classes).
Dashed edges describe scenario behavior, not RDF predicates. The message
action is also a `td:InteractionAffordance`, disjoint from
`bw:ObservableAffordance`. Only the observable affordance has BodyWeb
conditions. The form is a static design example, not a live endpoint.
