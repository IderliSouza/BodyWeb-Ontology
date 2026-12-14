# Executable SHACL + hypermedia discovery (experimental branch)

This proof of concept **does not modify the ontology or warehouse files on main**.
It explores BodyWeb ObservableAffordance plus a Danai-style recommended context;
both context and pre/postconditions are expressed in **SHACL Core**, without any
SPARQL queries embedded in the shapes.

## Run

From the repository root (Python 3.10+):

```bash
python -m pip install -r experiments/shacl-navigation/requirements.txt
python experiments/shacl-navigation/demo.py
python experiments/shacl-navigation/demo.py --after
python experiments/shacl-navigation/demo.py --overweight
```

The default run starts a **real localhost HTTP server** on port 8765, retrieves
RDF from `http://127.0.0.1:8765/id/warehouse`, navigates
`hmas:contains` → `bw:Body` → `hmas:exposesSignifier` →
`bw:signifies` → `bw:ObservableAffordance` → SHACL condition URLs,
and validates the discovered conditions.

To examine each RDF resource via curl in a second terminal:

```bash
python experiments/shacl-navigation/demo.py --serve
curl -H 'Accept: text/turtle' http://127.0.0.1:8765/id/warehouse
curl -H 'Accept: text/turtle' http://127.0.0.1:8765/id/charlieBody
curl -H 'Accept: text/turtle' http://127.0.0.1:8765/id/LoadWithinCapacity
```

The server is **local**, not a publicly deployed Linked Data endpoint. Open `http://127.0.0.1:8765/` in a browser to see the **raw Turtle RDF code** by default.
Semantic clients requesting `Accept: text/turtle` receive the correct RDF media type;
`?format=turtle` also explicitly requests Turtle. The optional old table is only
available using `?format=html`.
The local demo vocabulary now resolves under `http://127.0.0.1:8765/vocab/`,
including `http://127.0.0.1:8765/vocab/awaitingTransport`. The reserved
`example.org` domain is no longer used for ontology property URIs.
Restart the server after pulling changes. Other imported vocabularies
(WoT, HMAS, QUDT, BodyWeb) keep their standard public IRIs.

## Deliberate semantics and limits

- **Context**: is the fragile cargo awaiting transport? The recommended
  context shape is validated against the cargo discovered in the workspace.
- **Precondition**: is cargo mass <= declared ability capacity? The client
  traverses RDF, reads QUDT values with a declared kilogram unit, and creates
  a *local assessment projection* containing comparable numeric properties.
  SHACL Core's `sh:lessThanOrEquals` operates on those properties. This
  binding/projection is **client-side logic**, not automatic semantic
  inference by SHACL. The body does not store Bob's objective.
- **Postcondition**: is cargo currently in Bob's requested workspace? The
  client uses its own selected destination `ZoneB`; `--after` simulates
  a later RDF state. SHACL verifies the observed state, **not causation**.
- **Autonomy**: successful validation does not mean Charlie accepts a task.
- **Missing data**: are not proof that an agent is incapable; SHACL reports
  conformity to the supplied dataset.
- **Scope**: a single item, body, destination, kilogram unit; no route,
  collision, or commitment reasoning. The generic parameter-binding problem
  remains research work.
- **TD**: `SendMessage` is a distinct interaction affordance with a
  functional local simulated message endpoint. RDF navigation does not invoke it; the test invokes it separately. The in-memory receipt does not imply Charlie accepts or executes transport.
- **Ontology schema**: `ontology-extension.ttl` is an experimental
  *replacement proposal for affected domain/range axioms*. Do not load it
  together with the original main ontology and reason over both without
  removing the old `bw:signifies` range and condition domains.

## Files

- `vocab.ttl` — local, dereferenceable descriptions of demonstration classes/properties.
- `world-before.ttl` — Charlie, ability, goods, workspaces, signifier.
- `shapes.ttl` — recommended context, precondition and postconditions.
- `ontology-extension.ttl` — proposed schema changes (not active in main).
- `demo.py` — HTTP resource server, semantic link traversal, local
  binding/projection, SHACL Core validation.

## SendMessage interaction (separate from ObservableAffordance)

Open http://127.0.0.1:8765/actions/send-message in your browser while the local
server is running. GET provides JSON usage information, not a 404.

To simulate a message:

```bash
curl -X POST http://127.0.0.1:8765/actions/send-message \
  -H 'Content-Type: application/json' \
  -d '{"message":"Can you carry the fragile cargo?"}'
```

The example keeps an in-memory demo inbox only. This is not a real autonomous
Charlie and sending a message does not execute transport.

## Bob enters DockA and evaluates Charlie

For a self-contained demonstration (no separate server required):

```bash
python experiments/shacl-navigation/bob.py --demo
python experiments/shacl-navigation/bob.py --demo --overweight
```

With a server already running (`demo.py --serve`), simply run
`python experiments/shacl-navigation/bob.py` in another terminal.

Bob's objective is locally represented as `box01 at ZoneB`.
He retrieves the DockA RDF document through HTTP, discovers bodies and
signifiers, validates the *recommended context* against the cargo,
checks whether an ObservableAffordance advertises the expected destination
postcondition (`sh:equals demo:destination`), prepares a local assessment
from published QUDT values, and validates the capacity precondition with
pySHACL. A TD SendMessage is observed but **not invoked**.

**Important:** postcondition/goal matching is a deliberately small,
hard-coded recognition rule for this one SHACL pattern. It is not generic
goal-to-effect reasoning. This experiment validates *only the published
capacity*; it cannot establish that Charlie will accept a task, that
a route is available, or that transport will succeed.
