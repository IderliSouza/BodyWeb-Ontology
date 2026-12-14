# BodyWeb — Embodied Agents on the Web

**BodyWeb** is an OWL/RDF vocabulary for representing the Web embodiment
of autonomous agents. A body's published description exposes abilities,
signifiers, and advertised opportunities for interaction or autonomous
behavior. The research combines **HMAS**, **W3C Web of Things Thing
Descriptions**, **SHACL**, and the **SAMOD** ontology-development method.

## 🚀 Run the agent experiment: JaCaMo + Yggdrasil + Docker Compose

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
Charlie, David and Alice are real Jason agents. Each enters the local
**JaCaMo workspace** and publishes its own body RDF description dynamically
to the Yggdrasil HTTP API with `POST /workspaces/DockA/artifacts/`.
Yggdrasil creates real Web resources and their workspace containment links.

Bob discovers the published bodies via HTTP GET, retrieves
their abilities and signifiers, validates context and payload-capacity shapes
in **Java using Jena SHACL through CArtAgO**, and compares a specific
postcondition pattern against his private goal (`box01` should reach ZoneB).
Only Charlie matches all the checks.

| Agent | Signifier | Capacity | Context | SHACL capacity | Goal compatibility | Outcome |
| --- | --- | ---: | :---: | :---: | :---: | --- |
| **Charlie** | FragileTransportSignifier | 20 kg | yes | yes | yes | **Selected** |
| David | FastHandlingSignifier | 30 kg | yes | yes | no | Not selected |
| Alice | SmallParcelSignifier | 10 kg | no | no | no | Not selected |

After selecting Charlie, Bob sends a **Jason `achieve` message**
for `transport_fragile_goods(box01, zone_b)`. Charlie activates the
corresponding BDI goal and prints a `CHECK`; no actual transport is
performed and no commitment/acceptance protocol has been implemented.

Expected log excerpts (agent order is not guaranteed):

```text
[bob] BOB: 0 body resource(s) published; waiting for arrivals.
[charlie] CHARLIE: BODY PUBLISHED at http://localhost:8080/workspaces/DockA/artifacts/charlieBody
[alice] ALICE: BODY PUBLISHED at http://localhost:8080/workspaces/DockA/artifacts/aliceBody
[david] DAVID: BODY PUBLISHED at http://localhost:8080/workspaces/DockA/artifacts/davidBody
[bob] BOB: found 3 body resource(s).
[bob] BOB: candidate found: http://localhost:8080/workspaces/DockA/artifacts/charlieBody
[bob] BOB: request sent to charlie for box01 at zone_b.
[charlie] CHARLIE: CHECK — goal transport_fragile_goods triggered; cargo=box01 destination=zone_b. No task executed.
[bob] BOB: discovery and evaluation completed.
```

Yggdrasil's log may report HTTP **404** when an agent first checks whether
its body URI already exists. This expected lookup is followed by a successful
POST; it does not indicate that body publication failed.

**Scope and limitations:** Agents enter the JaCaMo workspace, **not**
Yggdrasil's native `join` API (disabled in this configuration). Bob
currently waits for exactly three published bodies before evaluating them:
dynamic publication is implemented, but fully event-driven discovery with
unknown population size is not. Message delivery uses Jason rather than
a callable `td:ActionAffordance`. The current SHACL evaluations are for
context and capacity, and goal/postcondition matching uses a specific
Java recognition rule rather than generalized planning.

[Complete experiment documentation](experiments/jacamo-yggdrasil/README.md) ·
[Docker setup](experiments/jacamo-yggdrasil/docker/README.md) ·
[Compose specification](experiments/jacamo-yggdrasil/compose.yaml)

## 📖 Ontology — current version 0.2.1

- **[BodyWeb ontology (Turtle)](ontology/bodyweb.ttl)** — primary vocabulary.
- **[SAMOD warehouse dataset](examples/warehouse.ttl)** — example RDF
  instances, QUDT mass/capacity values and SHACL NodeShapes.
- **[External ontology reuse and structural diagram](docs/ontology-reuse.md)** — HMAS, WoT TD, SHACL, QUDT and vocabulary provenance.
- **[Modeling decisions](docs/modeling-decisions.md)** — semantic boundaries,
  implemented validations and research limitations.

The core modeling distinction is:

| Term | Intended meaning |
| --- | --- |
| `bw:Body` | Embodied Web representation linked to an `hmas:Agent` |
| `bw:Ability` | Ability manifested through a body |
| `hmas:Signifier` | Descriptor exposed through the body |
| `bw:ObservableAffordance` | Behavior/effect advertised by a body, **not** directly callable via HTTP |
| `td:InteractionAffordance` | WoT Web interface (e.g. an actual callable action) |
| `bw:RecommendedContext` | SHACL condition assessing signifier relevance |
| `bw:Precondition` / `bw:Postcondition` | SHACL conditions associated with advertised observable behavior |

`bw:ObservableAffordance` and `td:InteractionAffordance` are declared
disjoint. The range of `bw:signifies` is explicitly modeled as their OWL union, not their intersection. Pre- and postconditions may be associated with either kind through the same union-domain pattern.
A recommended context is not itself an execution precondition.

### Reused ontologies and vocabularies

| Source | Terms used | Role |
| --- | --- | --- |
| **HMAS** | `hmas:Agent`, `hmas:Workspace`, `hmas:Artifact`, `hmas:ResourceProfile`, `hmas:Signifier`, `hmas:exposesSignifier` | Agent body, environment and signifier exposure |
| **WoT TD** | `td:Thing`, `td:InteractionAffordance` (plus its Action/Property/Event specializations) | Web-described bodies and direct interaction interfaces |
| **SHACL** | `sh:NodeShape`, `sh:property`, `sh:path`, `sh:hasValue`, `sh:equals`, `sh:lessThanOrEquals` | Relevant contexts, preconditions and postconditions |
| **QUDT** | `qudt:QuantityValue`, `qudt:numericValue`, `qudt:unit`, `unit:KiloGM` | Weight/capacity descriptions in RDF datasets |
| **Dublin Core Terms** | `dcterms:references`, `dcterms:description` | Documentation and metadata |

**[See the structural diagram by ontology](samod/scenario-02/diagram.md)** · **[Full reuse and imports documentation](docs/ontology-reuse.md)**.

HMAS and TD are declared via `owl:imports`. SHACL and QUDT are reused in
the data and referenced by the ontology; they are not silently treated as
new BodyWeb classes or additional OWL imports. The current Docker demo
advertises observable behaviors but does not deploy a callable WoT action.

## 🔎 Explore the RDF in your browser

**[Open the BodyWeb RDF Browser](https://iderlisouza.github.io/BodyWeb-Ontology/)**

The static website separates BodyWeb-defined terms from reused HMAS/WoT/SHACL/QUDT classes (including `td:InteractionAffordance`) and shows OWL class unions without listing anonymous RDF nodes as standalone resources.

It lets you navigate classes, properties and warehouse
instances by following RDF hyperlinks; it is **not** a live view of Docker's
Yggdrasil server. It is generated from the ontology and the static SAMOD
dataset, and includes English, Portuguese and French interface text.
See [RDF Browser documentation](RDF_BROWSER.md).

## 🧩 SAMOD scenarios and competency questions

The **SAMOD design dataset** contains Bob, Charlie and David. The executable
**Charlie/David/Alice variation** is distinct: it includes an additional
Alice body and different abilities for David.

- **[Scenario 1 — Warehouse observation](samod/scenario-01/scenario.md)**:
  agents, bodies and locations (3 competency questions).
- **[Scenario 2 — Analysing agents](samod/scenario-02/scenario.md)**:
  signifiers, abilities, recommended contexts, observable affordances,
  SHACL preconditions and postconditions (9 competency questions).
- [Scenario 1 diagram](samod/scenario-01/diagram.md) ·
  [Scenario 2 revised diagram](samod/scenario-02/diagram.md)

Each competency question is provided as a SPARQL `.rq` query alongside
expected JSON bindings. The revised Q6 distinguishes
`bw:ObservableAffordance` from a WoT interface, and Q7–Q8 retrieve the
linked SHACL conditions.

## ✅ Active validation and repository organization

`experiments/jacamo-yggdrasil/` is the single supported agent experiment.
The superseded Python `shacl-navigation` prototype and its workflow have
been removed. Python is still used for **independent ontology, SAMOD SPARQL
competency-question and static RDF browser tests**, not for the live
JaCaMo/SHACL execution.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m unittest discover -s tests
python scripts/show_results.py
```

GitHub Actions validate the ontology and browser, compile the Java artifact,
run the full Docker Compose scenario, and publish the static RDF Browser.
The SAMOD dataset and its 12 competency queries remain separate from the
dynamic Yggdrasil environment.
