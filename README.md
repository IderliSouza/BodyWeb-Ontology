# BodyWeb — Embodied Agents on the Web

**BodyWeb** is an OWL/RDF vocabulary for representing the Web embodiment
of autonomous agents. A body's published description exposes components, abilities and
signifiers that signal interaction possibilities. The research combines
**HMAS**, **W3C Web of Things Thing Descriptions**, **SHACL**, and the **SAMOD**
ontology-development method.

**Canonical namespace:** `https://iderlisouza.github.io/BodyWeb-Ontology/#`. This replaces the old w3id.org namespace; stored external RDF using the previous identifiers must be migrated.

## Explore BodyWeb — RDF Browser

**[Open the BodyWeb RDF Browser](https://iderlisouza.github.io/BodyWeb-Ontology/)** — the recommended starting point for exploring the ontology and its examples.

The static website prioritizes BodyWeb-defined classes, properties and formal
relations, with links to key HMAS, WoT TD and SHACL terms. The [SAMOD example
dataset](https://iderlisouza.github.io/BodyWeb-Ontology/dataset.html),
[ontology metadata](https://iderlisouza.github.io/BodyWeb-Ontology/about.html)
and [complete technical RDF index](https://iderlisouza.github.io/BodyWeb-Ontology/technical.html)
are separate views. External terms retain their local reference pages and
canonical IRIs; all original Turtle statements and resource URLs are preserved.

It lets you navigate classes, properties and warehouse instances by
following RDF hyperlinks. It is generated from the ontology and the static SAMOD
dataset, and includes English, Portuguese and French interface text.
See [RDF Browser documentation](RDF_BROWSER.md).

## BodyWeb Ontology — version 0.3.0

- **[BodyWeb ontology (Turtle)](ontology/bodyweb.ttl)** — primary vocabulary.
- **[SAMOD warehouse dataset](examples/warehouse.ttl)** — example RDF
  instances, QUDT mass/capacity values and SHACL NodeShapes.
- **[External ontology reuse and structural diagram](docs/ontology-reuse.md)** — HMAS, WoT TD, SHACL, QUDT and vocabulary provenance.
- **[Modeling decisions](docs/modeling-decisions.md)** — semantic boundaries,
  implemented validations and research limitations.

### Conceptual model

BodyWeb distinguishes an autonomous agent from its body. The body is a
Web resource through which other agents can discover its abilities and
signifiers. A workspace can contain bodies using `hmas:contains`.
A signifier is a perceptible cue that signals an interaction possibility
(affordance), supporting its discovery and interpretation by an observing agent.
A signifier can also recommend abilities and contexts relevant to the observer.
It does not establish that an interaction has taken place or will take place.

The main relationships are:

- `hmas:Agent` → `bw:hasBody` → `bw:Body`
- `hmas:Workspace` → `hmas:contains` → `bw:Body`
- `bw:Body` → `bw:hasComponent` → `bw:BodyComponent`
- `bw:Body` → `bw:hasAbility` → `bw:Ability`
- `bw:Body` → `hmas:exposesSignifier` → `hmas:Signifier`
- `hmas:Signifier` → `bw:recommendsAbility` → `bw:Ability`
- `hmas:Signifier` → `bw:recommendsContext` → `bw:RecommendedContext`
- `hmas:Signifier` → `bw:signifies` → `bw:ObservableAffordance` or `td:InteractionAffordance`
- `bw:ObservableAffordance` → `bw:hasPrecondition` / `bw:hasPostcondition` → corresponding condition

The core concepts are:

| Term | Intended meaning |
| --- | --- |
| `bw:Body` | Embodied Web representation linked to an `hmas:Agent` |
| `bw:Ability` | Ability manifested through a body |
| `bw:BodyComponent` | Discoverable part of a body; optionally typed as SOSA sensor, actuator, system, or WoT Thing |
| `hmas:Signifier` | Perceptible cue that signals an interaction possibility to an observing agent |
| `bw:ObservableAffordance` | Interaction possibility of the observable agent with its environment, identifiable through the signifiers of its body; not directly invocable by the observer through that body |
| `td:InteractionAffordance` | Interaction possibility for an observer with the observable agent's body, described through a WoT interface |
| `bw:RecommendedContext` | SHACL condition assessing signifier relevance |
| `bw:Precondition` / `bw:Postcondition` | SHACL conditions associated exclusively with observable affordances |

`bw:ObservableAffordance` and `td:InteractionAffordance` are declared
disjoint. A signifier may signal an observable affordance, a WoT interaction affordance, or separate affordances of both kinds. The range of `bw:signifies` is their OWL union, not their intersection. Both `bw:hasPrecondition` and `bw:hasPostcondition` have **only `bw:ObservableAffordance` as their domain**; they do not model conditions of a direct WoT interaction.
A recommended context is not itself an execution precondition.

For example, Charlie's body may expose a fragile-transport signifier that
signals both his possibility of interacting with the environment
through transporting fragile goods and the observer's possibility of interacting with
its body by sending a message requesting the transport. Sending the message
is not equivalent to executing the transport: the receiving agent retains
its autonomy.

### Discoverable body components and evidence

A body uses `bw:hasComponent` to identify parts, but `bw:BodyComponent`
is not automatically a SOSA system or WoT Thing. For example, Charlie's
precision gripper is a `sosa:Actuator`, its camera is a `td:Thing` and
`sosa:Sensor`, and its wheels can be a plain `bw:BodyComponent`.
The ability and signifier links remain on the body and are independent of
its component structure.

For `GoodsWithinGripperReach`, Bob follows `bw:hasComponent`, reads the
component's maximum reach and position, reads the cargo position in the
same coordinate frame, calculates a 2D distance and validates the resulting
evidence against a SHACL precondition. These coordinates are a **synthetic
scenario fixture**, not live sensor measurements or proof of obstacle-free
motion. See [RDF Browser](https://iderlisouza.github.io/BodyWeb-Ontology/)
and [Scenario 2](samod/scenario-02/scenario.md).

### Reused ontologies and vocabularies

| Source | Terms used | Role |
| --- | --- | --- |
| **HMAS** | `hmas:Agent`, `hmas:Workspace`, `hmas:Artifact`, `hmas:ResourceProfile`, `hmas:Signifier`, `hmas:contains`, `hmas:exposesSignifier` | Agent body, environment and signifier exposure |
| **SOSA/SSN** | `sosa:System`, `sosa:Sensor`, `sosa:Actuator` | Optional typing for particular body components; not mandatory or formally imported |
| **WoT TD** | `td:Thing`, `td:InteractionAffordance` (plus its Action/Property/Event specializations) | Web-described bodies and direct interaction interfaces |
| **SHACL** | `sh:NodeShape`, `sh:property`, `sh:path`, `sh:hasValue`, `sh:equals`, `sh:lessThanOrEquals` | Relevant contexts, preconditions and postconditions |
| **QUDT** | `qudt:QuantityValue`, `qudt:numericValue`, `qudt:unit`, `unit:KiloGM` | Weight/capacity descriptions in RDF datasets |
| **Dublin Core Terms** | `dcterms:references`, `dcterms:description` | Documentation and metadata |

**[See the structural diagram by ontology](samod/scenario-02/diagram.md)** · **[Full reuse and imports documentation](docs/ontology-reuse.md)**.

HMAS and TD are declared via `owl:imports`. SOSA, SHACL and QUDT are reused in
the data and referenced by the ontology; they are not silently treated as
new BodyWeb classes or additional OWL imports. Scenario 3 describes WoT
message actions on each body in the static warehouse dataset, with
illustrative form targets.

## SAMOD scenarios and competency questions

BodyWeb is developed through SAMOD, using a warehouse case with Bob,
Charlie and David to progressively introduce the concepts and validate them
against competency questions.

- **[Scenario 1 — Warehouse observation](samod/scenario-01/scenario.md)**:
  agents, bodies and locations (3 competency questions).
- **[Scenario 2 — Analysing agents](samod/scenario-02/scenario.md)**:
  signifiers, components, abilities, recommended contexts, observable affordances,
  SHACL preconditions and postconditions (11 competency questions).
- **[Scenario 3 — Requesting transport through a message](samod/scenario-03/scenario.md)**:
  discovering a way to send Charlie a loading request without directly
  performing the transport (1 competency question).
- Diagrams: [Scenario 1](samod/scenario-01/diagram.md) ·
  [Scenario 2](samod/scenario-02/diagram.md) ·
  [Scenario 3](samod/scenario-03/diagram.md)

Each competency question is provided as a SPARQL `.rq` query alongside
expected JSON bindings. The revised Scenario 2 Q9 distinguishes
`bw:ObservableAffordance` from a WoT interface, while Q10–Q11 retrieve the
linked SHACL preconditions and postconditions. Scenario 3's Q1 retrieves the interaction affordance
for sending a message, its invocation target and input type.

## Ontology and SAMOD validation

Python is used for independent tests of the ontology, the 15 SAMOD SPARQL
competency questions and the static RDF Browser. These tests can be run
from the repository root without starting the agent experiment.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m unittest discover -s tests
python scripts/show_results.py
```

GitHub Actions validate the ontology, competency queries and browser,
and automatically publish the static RDF Browser.

## Executable experiment — JaCaMo + Yggdrasil

The experiment demonstrates how agents publish and discover bodies, navigate
RDF descriptions, evaluate interaction possibilities signaled by the bodies,
and request that a collaborator realize a corresponding interaction. It
implements a minimal subset of the SAMOD warehouse scenarios,
using the same agents but a separate runtime dataset.

### Running with Docker Compose

This is the supported executable multiagent proof of concept. Docker builds
**Yggdrasil** (a real HTTP/RDF hypermedia environment) and runs
**JaCaMo/Jason agents**, a **CArtAgO Java artifact**, and **Apache Jena SHACL**.
Host Java, Python and Gradle are **not required** for the agent experiment.

```bash
git clone https://github.com/IderliSouza/BodyWeb-Ontology.git
cd BodyWeb-Ontology/experiments/jacamo-yggdrasil
docker compose up --build
```

If updating an existing checkout, run `git pull origin main` from the
repository root before rebuilding. To stop the environment, press Ctrl+C
and run `docker compose down` from the experiment folder.

### Runtime behavior

**DockA starts with no agent bodies** (only the static cargo `box01`).
Bob, Charlie and David each enter the local JaCaMo workspace, own an
individual CArtAgO `BodyArtifact` and dynamically publish their own RDF
body description to Yggdrasil by HTTP POST. Each body exposes a
`bodyURI` pointing to its semantic description. The shared `bodyWebClient`
artifact is not a body. Body addresses, RDF resources and publisher identities
are supplied in `main.jcm`; the reusable Java client does not know the
scenario agent names, host, or workspace in advance.

The Docker build patches the pinned Yggdrasil revision to preserve the
agent-provided `bw:Body` graph without generic administrative signifiers
or an additional `#artifact` identity. The workspace links directly to
the body URI via `hmas:contains`. Graph isomorphism is checked after publication.

Bob, the observing agent, discovers the other two bodies via HTTP GET,
retrieves their abilities and signifiers and assesses the signaled observable
affordances. Through CArtAgO and Java/Jena SHACL, Bob checks the relevance
of the recommended context and the capacity precondition, and compares a
specific destination postcondition pattern against his
private goal (`box01` should reach ZoneB). Only Charlie matches all checks.

| Agent | Signifier | Capacity | Recommended context | Capacity precondition | Destination postcondition pattern matches goal | Outcome |
| --- | --- | ---: | :---: | :---: | :---: | --- |
| Bob | Supervisor (no candidate signifier) | — | — | — | — | Observer |
| **Charlie** | FragileTransportSignifier | 20 kg | yes | yes | yes | **Selected** |
| David | FastTransportSignifier | 20 kg | yes | yes | no | Not selected |

Charlie's signifier signals the observable possibility of fragile transport;
David's signals fast transport. These cues do not represent the body's physical
components or prove that the advertised actions can currently be performed.

After selecting Charlie, Bob sends a Jason `achieve` message for
`transport_fragile_goods(box01, zone_b)`. Charlie activates the corresponding
BDI goal and prints a `CHECK`; no actual transport or formal commitment occurs.

Expected log excerpts (agent order is not guaranteed):

```text
[bob] BOB: BODY PUBLISHED at http://localhost:8080/workspaces/DockA/artifacts/bobBody
[charlie] CHARLIE: BODY PUBLISHED at http://localhost:8080/workspaces/DockA/artifacts/charlieBody
[david] DAVID: BODY PUBLISHED at http://localhost:8080/workspaces/DockA/artifacts/davidBody
[bob] BOB: found 2 body resource(s).
[bob] BOB: candidate found: http://localhost:8080/workspaces/DockA/artifacts/charlieBody
[bob] BOB: request sent to charlie for box01 at zone_b.
[charlie] CHARLIE: CHECK — goal transport_fragile_goods triggered; cargo=box01 destination=zone_b. No task executed.
[bob] BOB: discovery and evaluation completed.
```

Initial HTTP 404 responses are expected when each agent checks whether its
body URI already exists before POST.



GitHub Actions also compile the Java artifact and validate the Docker Compose
scenario.

[Complete experiment documentation](experiments/jacamo-yggdrasil/README.md) ·
[Docker setup](experiments/jacamo-yggdrasil/docker/README.md) ·
[Compose specification](experiments/jacamo-yggdrasil/compose.yaml)
