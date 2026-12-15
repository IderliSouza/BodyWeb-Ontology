# Minimal executable SAMOD warehouse — JaCaMo + Yggdrasil

**Supported proof of concept:** available on `main`.

Bob, Charlie and David each have their **own CArtAgO `BodyArtifact` instance**:
`bobBody`, `charlieBody`, `davidBody`. The JaCaMo workspace still has
a single `bodyWebClient` (`BodyWebClientArtifact`) for generic remote RDF
navigation and SHACL assessment, but **the client is not their body**.

## Run

```bash
git switch main
git pull origin main
cd experiments/jacamo-yggdrasil
docker compose down
docker compose up --build
```

Later runs without code changes: `docker compose down && docker compose up`.

## Body/Web identity and semantics

Each CArtAgO `BodyArtifact` has only an observable `bodyURI` (and one
`publish` operation). Its URI is also returned when the owner publishes the
RDF document via the Yggdrasil HTTP API. The individual Java artifact is the
agent's CArtAgO body; the same agent's `bw:Body` resource is its Web-facing
semantic description. Other JaCaMo agents can focus on the body artifact to
perceive `bodyURI`, HTTP GET the RDF and navigate the links. Remote Web
agents need only the Yggdrasil workspace containment links.

The Docker build applies a small checked-in patch to the pinned upstream
Yggdrasil. A Turtle POST whose allocated resource IRI has type `bw:Body`
stores the agent's RDF graph without generic ResourceProfile, management
signifiers, HTTP forms, or the extra `#artifact` identity. The workspace
retains a direct `hmas:contains` link to the canonical body IRI, so discovery
still works. Generic non-body resources preserve their standard representation.
The publisher verifies RDF graph isomorphism after HTTP GET (including
blank nodes), so extra or missing triples cause publication to fail.

The following relationships belong **only to RDF**, not Java fields:
- `bw:hasBody` links the `hmas:Agent` resource to its `bw:Body`.
- `bw:hasLocation` links the body to DockA (an `hmas:Workspace`).
- `bw:hasAbility` describes abilities.
- `hmas:exposesSignifier` exposes signifiers.
- `bw:signifies` links each signifier to an observable affordance; the
  affordance's pre/postconditions remain in RDF/SHACL.

`bw:hasLocation` is used by this experiment instance as discussed for the
BodyWeb model; if publishing ontology-level axioms, declare that predicate
there as well. The example `#agent` resources are HTTP-fragment IRIs
present in the corresponding body Turtle document, so their `bw:hasBody`
links can be retrieved by dereferencing each body resource.

The Jason plans no longer keep local duplicate `ability`, `signifier`,
`capacity_kg` or `body_uri` beliefs. Java does not repeat those semantic
facts. Bob's evaluation still obtains signifiers, SHACL context, mass,
carrying ability and postcondition patterns from live Yggdrasil RDF.

## Scenario

DockA starts with only `box01`, one 15 kg fragile shipment item from the
SAMOD warehouse scenario. ZoneB is Bob's intended destination. Body RDF
documents are **not preloaded**; each live agent calls `publish` on its
own body artifact after joining the JaCaMo local workspace. The three body
URIs are:
- `http://localhost:8080/workspaces/DockA/artifacts/bobBody`
- `http://localhost:8080/workspaces/DockA/artifacts/charlieBody`
- `http://localhost:8080/workspaces/DockA/artifacts/davidBody`

Bob excludes his own body from discovery and assesses Charlie and David.
Charlie advertises fragile transport (20 kg) and matches the postcondition
pattern; David advertises fast transport (20 kg) but not that destination
pattern. Bob's destination is bound to the local assessment graph; matching
only recognizes the advertised SHACL equality pattern, not a future effect. Bob sends a Jason `achieve` message to Charlie, whose plan logs
`CHECK`; **no actual transport executes**.

## Expected runtime evidence

```text
[Cartago] artifact bobBody: bodyweb.BodyArtifact(bob) at local created.
[Cartago] artifact charlieBody: bodyweb.BodyArtifact(charlie) at local created.
[Cartago] artifact davidBody: bodyweb.BodyArtifact(david) at local created.
[bob] BOB: BODY PUBLISHED at .../bobBody
[charlie] CHARLIE: BODY PUBLISHED at .../charlieBody
[david] DAVID: BODY PUBLISHED at .../davidBody
[bob] BOB: found 2 body resource(s).
[bob] BOB: body=.../charlieBody context=true capacity=true postcondition_matches_goal=true
[bob] BOB: body=.../davidBody context=true capacity=true postcondition_matches_goal=false
[charlie] CHARLIE: CHECK — goal transport_fragile_goods triggered
```

Artifact startup log formatting is runtime-dependent; discovery order is
not guaranteed. Initial Yggdrasil 404s when checking unpublished resources
are expected.

## Boundaries

Bob currently discovers peers through Yggdrasil's workspace containment,
not by focusing on their individual CArtAgO artifacts. The runtime warns
that the artifact_name annotation needs workspace information; this is a
known limitation of the controlled experiment.


JaCaMo uses its local workspace, not the disabled Yggdrasil `/join`
endpoint. The CArtAgO artifact and the Yggdrasil HTTP resource are
**linked by URI**, not synchronized bidirectionally with a native CArtAgO
body extension. The Yggdrasil Web resource is an RDF projection, not a
second independent Java data model.

This is still a minimal SHACL/BDI collaboration example: no route,
reachability or priority validation, no generic Web affordance invocation,
and no cargo transport. `localhost:8080` works across the two Docker
services only because JaCaMo shares Yggdrasil's network namespace;
other hosts need an accessible public base URI.

[Docker notes](docker/README.md)
