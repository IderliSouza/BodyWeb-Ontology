# JaCaMo + Yggdrasil — agent-owned Web bodies (experimental)

## Run

```bash
cd experiments/jacamo-yggdrasil
docker compose down
docker compose up --build --force-recreate
```

**DockA starts without Charlie, David or Alice body resources.** Yggdrasil's
startup configuration contains only warehouse, DockA, ZoneB, the vocabulary,
and `box01`. The three body RDF templates are instead **packaged with the
JaCaMo agents**, at `src/main/resources/bodies/`, and are not staged in
the Yggdrasil server container.

On startup each real Jason agent (Charlie, David, Alice) joins the **JaCaMo
`local` workspace**, focuses the `discovery` CArtAgO artifact, and runs its
`!ready` goal. That goal invokes `publishBody(Name, BodyURI)`: the artifact
loads that agent's packaged Turtle description and **POSTs it to the real
Yggdrasil endpoint** `/workspaces/DockA/artifacts/` with `Slug: charlieBody`
(or the corresponding other name) and `Content-Type: text/turtle`.
Yggdrasil persists each new artifact and updates DockA's `hmas:contains` links.
This is **dynamic Web publication**, not preloading or inserting a hard-coded
list of bodies in Bob's discovery logic.

Bob polls DockA until it sees all **3 dynamically published bodies**, then
reads each live RDF resource and assesses signifier context and capacity
with Jena SHACL. Bob's destination is bound to the local assessment graph,
but the postcondition comparison only recognizes the advertised SHACL
destination-equality pattern; it does not prove a future effect.
Charlie alone matches the fragile
15 kg shipment. Bob sends him a Jason `achieve` message; Charlie prints a
`CHARLIE: CHECK` when `transport_fragile_goods(box01, zone_b)` is activated.
No movement or commitment is executed.

### Expected log

```text
[charlie] CHARLIE: BODY PUBLISHED at http://localhost:8080/workspaces/DockA/artifacts/charlieBody
[david] DAVID: BODY PUBLISHED at http://localhost:8080/workspaces/DockA/artifacts/davidBody
[alice] ALICE: BODY PUBLISHED at http://localhost:8080/workspaces/DockA/artifacts/aliceBody
[bob] BOB: found 3 body resource(s).
[bob] BOB: candidate found: http://localhost:8080/workspaces/DockA/artifacts/charlieBody.
[bob] BOB: request sent to charlie for box01 at zone_b.
[charlie] CHARLIE: CHECK — goal transport_fragile_goods triggered; cargo=box01 destination=zone_b. No task executed.
```

## Important architectural distinction

The pinned Yggdrasil runs with `environment.enabled=false`, so its native
HTTP `POST /workspaces/DockA/join` route is disabled. Thus **joining** occurs
in the real JaCaMo/CArtAgO workspace, and agents then independently register
their body artifact in the remote Yggdrasil DockA workspace using its supported
HTTP POST artifact-creation API. This is not Yggdrasil's native agent-join
protocol or a Yggdrasil-side running agent; the Web resources are still hosted
on Yggdrasil. A future step can enable Yggdrasil's native CArtAgO environment
and its join/leave lifecycle.

Yggdrasil may enrich the POSTed RDF graph with platform signifiers such as
`#updateArtifact`. Bob filters for signifiers that actually describe a
BodyWeb recommended context and affordance rather than taking the first
`hmas:exposesSignifier` statement. The three agent-owned Turtle documents
also declare `demo:jasonAgentName` for message routing.

The body-to-Jason binding `demo:jasonAgentName` remains demonstration-specific,
not a new BodyWeb ontology axiom. Body publication is idempotent when the same
body resource already exists (a second request does not create another one).
The container resets the in-memory RDF store whenever Yggdrasil is recreated.

## Diagnostics

```bash
docker compose logs -f bob
curl -H 'Accept: text/turtle' http://localhost:8080/workspaces/DockA
curl -H 'Accept: text/turtle' http://localhost:8080/workspaces/DockA/artifacts/charlieBody
docker compose down
```

See [Docker details](docker/README.md).
