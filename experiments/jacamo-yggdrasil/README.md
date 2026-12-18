# Minimal executable SAMOD warehouse — JaCaMo + Yggdrasil

**Supported proof of concept:** available on `main`.

Bob, Charlie and David each have their **own CArtAgO `BodyArtifact` instance**:
`bobBody`, `charlieBody`, `davidBody`. The JaCaMo workspace still has
a single `bodyWebClient` (`BodyWebClientArtifact`) for generic remote RDF
navigation and SHACL assessment, but **the client is not their body**.

The RDF vocabulary now uses `https://iderlisouza.github.io/BodyWeb-Ontology/#` across the ontology,
Java client, Yggdrasil patch, sample bodies and SPARQL queries. Rebuild Docker
images after pulling this change. Existing externally stored RDF using the
former namespace must be migrated.

**Workspace membership:** the Yggdrasil workspace is an `hmas:Workspace`
and publishes `hmas:contains` links to the body resources after publication.
Individual body RDF files do not declare a separate `bw:hasLocation` property:
that predicate does not exist in the BodyWeb ontology. Bob discovers bodies
by HTTP GET of the workspace's containment graph.


## Run

```bash
git switch main
git pull origin main
cd experiments/jacamo-yggdrasil
docker compose down
docker compose up --build
```

Later runs without code changes: `docker compose down && docker compose up`.

## Configuration and reusable Java client

The scenario supplies the workspace HTTP address, resource slug, RDF classpath
resource, and publisher WebID header in `main.jcm`, for example:

```java
artifact inspectorBody: bodyweb.BodyArtifact(
    "https://factory.example/workspaces/inspection",
    "unit-17",
    "/bodies/inspector.ttl",
    "urn:example:agent:inspector"
)
```

This is an illustrative configuration: the server and matching RDF file must
exist. The slug need not match the agent name or end in Body. The RDF must
describe the configured body URI; publishing verifies the returned graph.
The publisher WebID header is identification metadata, not an authentication
or authorization guarantee. The Java classes contain no fixed list of agents,
workspace names, deployment host, or body filenames.

The AgentSpeak scenario configures the workspace, cargo, destination,
transport vocabulary namespace, local recipient RDF predicate and a polling
interval (currently 1000 ms). Bob repeatedly discovers and assesses available
bodies until the first suitable collaborator is found; there is no minimum
peer count or discovery timeout. Discovery excludes the observer by its body URI, rather than a
Jason name, and stores the result separately for each observer. The
`TransportAssessment` class contains the domain-specific mass and destination
policy; it is not a general affordance interpreter or goal reasoner. It does
not mix evidence from distinct observable affordances. Other environments
can reuse the generic publication/discovery operations with different addresses.
The continuous search is implemented in `bob.asl`; the Java client is unchanged.
Each scan evaluates the current workspace RDF. When no candidate passes all
four conditions, Bob waits for the configured interval and searches again.
Once a candidate qualifies, Bob stops evaluating further bodies and sends
one Jason `achieve` request. This is not acknowledgment of task completion.

For a new deployment, keep `main.jcm`, body RDF, environment RDF/configuration
and AgentSpeak scenario parameters consistent. The checked-in warehouse
configuration uses localhost because the two Docker services share their
network namespace. The generic Java client does not require that address.

Run the additional regression checks (including an actual local HTTP round-trip
with alternative names and workspace addresses):

```bash
gradle checkGenericClient
```

## Body/Web identity and semantics

Each CArtAgO `BodyArtifact` has only an observable `bodyURI` (and one
`publishBody` operation). Its URI is also returned when the owner publishes the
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
- `bw:hasComponent` links the body to its components. Charlie publishes a
  precision gripper (`bw:BodyComponent, sosa:Actuator`), a camera
  (`bw:BodyComponent, sosa:Sensor, td:Thing`) and plain motorized wheels.
  David also publishes a Web-described wheel drive (`bw:BodyComponent, td:Thing`).
  These descriptions are in body RDF fragments; there is no separate
  HTTP component endpoint in this demonstration.
- `bw:hasAbility` associates a body with an ability manifested by its agent.
- `hmas:exposesSignifier` links a body to a signifier that signals interaction possibilities.
- `bw:signifies` links each signifier to the interaction possibility it signals
  (an observable affordance in this executable subset); the
  affordance's pre/postconditions remain in RDF/SHACL.

`bw:hasLocation` is used by this experiment instance as discussed for the
BodyWeb model; if publishing ontology-level axioms, declare that predicate
there as well. The example `#agent` resources are HTTP-fragment IRIs
present in the corresponding body Turtle document, so their `bw:hasBody`
links can be retrieved by dereferencing each body resource.

The Jason plans no longer keep local duplicate `ability`, `signifier`,
`capacity_kg` or `body_uri` beliefs. Java does not repeat those semantic
facts. Bob's evaluation still obtains signifiers, recommended-context shapes, mass,
carrying ability and postcondition patterns from live Yggdrasil RDF.

The operations are `publishBody` (on each BodyArtifact),
`discoverBodiesInWorkspace` and `discoveredBodyAt` (body discovery),
`assessObservableTransportAffordances` (scenario-specific assessment), and
`resolveJasonRecipientForBody` (demo-specific communication routing). The
assessment returns recommended-context relevance, the capacity and
component-derived reach precondition results, and destination postcondition
pattern compatibility. It does not validate all scenario preconditions,
particularly route and priority constraints, or establish success.

## Scenario

Reach assessment follows `bw:hasComponent`, reads the gripper's simulated
position (0.0, 0.0) metres and maximum reach (1.5 m), then reads cargo
position (0.6, 0.8) metres in the *same DockA coordinate frame*.
The resulting 1.0 m distance satisfies the `GoodsWithinGripperReach` SHACL
shape. Without the component link, same coordinate frame or adequate reach,
Bob must not mark the precondition satisfied. This is a **static geometry
fixture**, not sensor polling, real kinematics or obstacle detection.

DockA starts with only `box01`, one 15 kg fragile shipment item from the
SAMOD warehouse scenario. ZoneB is Bob's intended destination. Body RDF
documents are **not preloaded**; each live agent calls `publishBody` on its
own body artifact after joining the JaCaMo local workspace. The three body
URIs are:
- `http://localhost:8080/workspaces/DockA/artifacts/bobBody`
- `http://localhost:8080/workspaces/DockA/artifacts/charlieBody`
- `http://localhost:8080/workspaces/DockA/artifacts/davidBody`

Bob, the observing agent, excludes his own body and repeatedly assesses the
observable affordances signaled by signifiers exposed on available bodies.
Charlie and David are the agents in this sample deployment, but Bob does not
wait for a fixed number of bodies. If no suitable collaborator is present,
Bob keeps polling DockA every second until one appears.
Charlie's fragile-transport signifier signals the possibility of transporting fragile goods
(20 kg capacity) and its observable affordance matches the postcondition pattern.
David's fast-transport signifier signals the possibility of fast transport (20 kg capacity),
but its observable affordance does not match that destination pattern. Bob's destination is bound to the local assessment graph; matching
only recognizes the SHACL equality pattern linked to the observable affordance, not a future effect. Bob sends a Jason `achieve` message to Charlie, whose plan logs
`CHECK`; **no actual transport executes**.

## Expected runtime evidence

```text
[Cartago] artifact bobBody: bodyweb.BodyArtifact(bob) at local created.
[Cartago] artifact charlieBody: bodyweb.BodyArtifact(charlie) at local created.
[Cartago] artifact davidBody: bodyweb.BodyArtifact(david) at local created.
[bob] BOB: BODY PUBLISHED at .../bobBody
[charlie] CHARLIE: BODY PUBLISHED at .../charlieBody
[david] DAVID: BODY PUBLISHED at .../davidBody
[bob] BOB: discovered 2 peer body resource(s) in this scan.
[bob] BOB: body=.../charlieBody recommended_context_matches=true capacity_precondition_satisfied=true destination_postcondition_pattern_matches_goal=true gripper_reach_precondition_satisfied=true
[charlie] CHARLIE: CHECK — goal transport_fragile_goods triggered
```

Artifact startup log formatting is runtime-dependent; discovery order is
not guaranteed. Bob may evaluate David first (and report insufficient evidence),
but once Charlie qualifies Bob stops scanning and sends one request. If nobody
qualifies, expect repeated `no suitable collaborator yet; searching again`
logs at approximately one-second intervals. Initial Yggdrasil 404s when
checking unpublished resources are expected.

## Boundaries

Bob currently discovers peers through Yggdrasil's workspace containment,
not by focusing on their individual CArtAgO artifacts. Publication calls
explicitly supply the name of their local CArtAgO workspace with the
artifact name.


JaCaMo uses its local workspace, not the disabled Yggdrasil `/join`
endpoint. The CArtAgO artifact and the Yggdrasil HTTP resource are
**linked by URI**, not synchronized bidirectionally with a native CArtAgO
body extension. The Yggdrasil Web resource is an RDF projection, not a
second independent Java data model.

This is still a minimal SHACL/BDI collaboration example: synthetic 2D
reachability is checked, but not route availability, priority conditions,
real-world reachability, path planning, or obstacles. No generic Web affordance
is invoked and no physical cargo transport occurs. `localhost:8080` works across the two Docker
services only because JaCaMo shares Yggdrasil's network namespace;
other hosts need an accessible public base URI.

[Docker notes](docker/README.md)
