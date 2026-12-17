# Minimal executable SAMOD warehouse — JaCaMo + Yggdrasil

**LLM experiment:** `experiment/jacamo-yggdrasil-llm`. Local Ollama inference
on RDF observed in Yggdrasil; no API key or paid model API is required.
This branch preserves the ontology and body RDF of the symbolic experiment.

Bob, Charlie and David each have their **own CArtAgO `BodyArtifact` instance**:
`bobBody`, `charlieBody`, `davidBody`. The JaCaMo workspace still has
a single `bodyWebClient` (`BodyWebClientArtifact`) for generic remote RDF
navigation and SHACL assessment, but **the client is not their body**.

## Run

```bash
git fetch origin
git switch experiment/jacamo-yggdrasil-llm
git pull --ff-only origin experiment/jacamo-yggdrasil-llm
cd experiments/jacamo-yggdrasil
docker compose down
docker compose up --build
```

The Compose stack starts Ollama locally and pulls the selected model before
starting JaCaMo. The first run needs internet access for Docker images and model
weights; inference subsequently runs inside the local Ollama service. There is
no authentication token or external inference endpoint. By default we use
`qwen2.5:7b` (approximately 4.7 GB of weights; additional RAM is needed).
For lower-memory machines, try:

```bash
BODYWEB_LLM_MODEL=qwen2.5:3b docker compose up --build
```

The 3B model may be less reliable. CPU inference can be slow; a GPU is not
required. The model is persisted in the `ollama_models` Docker volume; do not
use `docker compose down -v` if you want to keep the downloaded model.
The `ollama-pull` service exiting successfully is normal. Later runs:
`docker compose down && docker compose up` (use the same model variable if
changed). The Ollama API is not published to the host.

## LLM reasoning and symbolic verification

Only the observing agent Bob focuses on `llmReasoner` (a separate
`LlmReasoningArtifact`), in addition to the existing body and Web client.
Bob publishes his body and uses the workspace containment links to discover
other body resources. The advisor retrieves fresh RDF via HTTP GET:

- the workspace, the Thing in Bob's private goal, and the destination;
- Bob's body and the discovered body descriptions, including their signifiers,
  abilities, recommended contexts and pre/postconditions.

The Java client sends those live graphs (Turtle), the goal and the permitted
Jason task to the local Ollama `/api/chat` endpoint with a JSON output schema.
The model proposes an actual body IRI, an Observable Affordance IRI, a task
and a concise explanation, or declines (`none`). The model does not have
HTTP tools or permission to invoke agent actions; discovery is performed by
Bob's CArtAgO client. Names of candidates are not hardcoded. The LLM chooses
whether and to whom to propose the configured transport achievement request;
it does not invent arbitrary Jason plans.

The client checks the returned IRIs against the observed graph and the task
against the configured allowed achievement. Bob then uses
`verifyProposedAffordance` to validate the selected Observable Affordance's
recommended context, all published preconditions and configured destination
postcondition pattern using the existing symbolic evaluator. Only a supported
proposal triggers Jason `.send(..., achieve, transport_fragile_goods(...))`.
If the model abstains, fails, invents identifiers or the checks fail, Bob sends
no request (no deterministic fallback). The model explanation is logged for
inspection, not treated as verified RDF evidence. Neither a proposal nor a
message establishes acceptance or execution.

A model can make an incorrect choice; Charlie is the expected collaborator,
not a guaranteed model result. This experiment is designed for the local
trusted warehouse dataset; it is not a secure interpreter of arbitrary Web
content. Source files: `LlmReasoningArtifact.java`, `OllamaTaskAdvisor.java`,
`bob.asl`, and `compose.yaml`.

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
assessment role predicates, goal pattern, local recipient RDF predicate and expected
peer count. Discovery excludes the observer by its body URI, rather than a
Jason name, and stores the result separately for each observer. The
`ObservableAffordanceAssessment` class discovers recommended contexts and
all preconditions via the BodyWeb links and delegates validation to SHACL.
The observing agent supplies the Thing, body and destination role predicates
and the property path of its private goal. `GoalPatternAssessment` recognizes
that configured SHACL equality pattern; it is not a general goal reasoner.
The evaluator does not mix evidence across signifiers or affordances.
The temporary assessment node binds task resources without publishing any
administrative data on the body. SHACL-SPARQL constraints in the body describe
the capacity comparison, including the units; Java does not know these domain
properties. Recommended contexts are evaluated on the Thing, preconditions on
the assessment node. Shapes are expected in the retrieved body graph; missing
or nonconforming conditions are insufficient evidence. Use trusted shapes in
this proof of concept; remote SPARQL SERVICE and external dataset clauses are rejected.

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

The operations include `publishBody`, `discoverBodiesInWorkspace`,
`proposeTask`, `verifyProposedAffordance` and `resolveJasonRecipientForBody`.
The symbolic assessment remains available to check whether the model's
proposal has sufficient evidence; it cannot establish future success.


## Scenario

DockA starts with only `box01`, one 15 kg fragile shipment item from the
SAMOD warehouse scenario. ZoneB is Bob's intended destination. Body RDF
documents are **not preloaded**; each live agent calls `publishBody` on its
own body artifact after joining the JaCaMo local workspace. The three body
URIs are:
- `http://localhost:8080/workspaces/DockA/artifacts/bobBody`
- `http://localhost:8080/workspaces/DockA/artifacts/charlieBody`
- `http://localhost:8080/workspaces/DockA/artifacts/davidBody`

Bob excludes his own body and sends the discovered RDF to the local LLM.
Charlie's signifier signals the possibility of fragile transport; David's
signifier signals fast transport. The LLM is expected to identify Charlie as
a potential collaborator for Bob's task. Jason sends the request only after
validation. Charlie's plan logs receipt; no actual transport executes.

## Expected runtime evidence (illustrative, not recorded model output)

```text
[bob] BOB: found 2 body resource(s).
[bob] BOB: reading live RDF and asking the local LLM for a collaboration proposal.
[bob] BOB: LLM proposal=true body=.../charlieBody affordance=...#TransportFragileGoods task=transport_fragile_goods reason=...
[bob] BOB: symbolic verification of LLM proposal=true
[bob] BOB: LLM task request sent to charlie for box01 at zone_b.
[charlie] CHARLIE: CHECK — goal transport_fragile_goods triggered; cargo=box01 destination=zone_b. No task executed.
```

If the model fails, abstains or chooses an unsupported possibility, no task
request is sent. Initial Yggdrasil 404s when checking unpublished resources
are expected. `gradle checkGenericClient` includes an HTTP contract test
with a mocked Ollama response; it does not assess real LLM inference quality.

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

This is still a minimal SHACL/BDI collaboration example: no route,
reachability or priority validation, no generic Web affordance invocation,
and no cargo transport. `localhost:8080` works across the two Docker
services only because JaCaMo shares Yggdrasil's network namespace;
other hosts need an accessible public base URI.

[Docker notes](docker/README.md)
