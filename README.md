# BodyWeb — Embodied Agents on the Web

**BodyWeb** is an OWL/RDF vocabulary for representing the Web embodiment
of autonomous agents. A body's published description exposes abilities,
signifiers, and advertised opportunities for interaction or autonomous
behavior. The research combines **HMAS**, **W3C Web of Things Thing
Descriptions**, **SHACL**, and the **SAMOD** ontology-development method.

## 🚀 Run the agent experiment: JaCaMo + Yggdrasil + Docker Compose

**The runnable demonstration is a first-class part of this repository.**
It builds real **Yggdrasil** (an HTTP/RDF hypermedia environment) and
**JaCaMo** (Jason BDI agent + CArtAgO artifact + Apache Jena/SHACL)
inside Docker. You do **not** need to install Java, Gradle or Yggdrasil
on the host.

```bash
git clone https://github.com/IderliSouza/BodyWeb-Ontology.git
cd BodyWeb-Ontology/experiments/jacamo-yggdrasil
docker compose up --build
```

Open [Dock A on the local Yggdrasil server](http://localhost:8080/workspaces/DockA)
while the services are running. The Compose healthcheck waits for the
workspace's RDF representation before starting Bob.

**What Bob does:** The Jason agent begins with a private goal, to get
`box01` to `ZoneB`. Its CArtAgO artifact discovers three Web bodies
using HTTP GET, reads the BodyWeb RDF descriptions, evaluates the
signifier's recommended context and the transport-capacity precondition
using Jena SHACL, and compares an advertised postcondition with its goal.
The Jason agent makes the final candidate decision.

| Body in Dock A | Signifier | Cargo capacity | Context | Capacity | Goal match | Bob's decision |
| --- | --- | ---: | :---: | :---: | :---: | --- |
| **Charlie** | FragileTransportSignifier | 20 kg | yes | yes | yes | **Potential collaborator** |
| David | FastHandlingSignifier | 30 kg | yes | yes | no | Not selected |
| Alice | SmallParcelSignifier | 10 kg | no | no | no | Not selected |

This is a **controlled three-body test**: the matching transport signifier belongs to Charlie, while Bob's
AgentSpeak logic remains unchanged. Bob evaluates each body even when it rejects one. The order
of discovered resources is not guaranteed.

You should see log statements similar to:

```text
[bob] BOB: found 3 body resource(s).
[bob] BOB: candidate found: http://localhost:8080/workspaces/DockA/artifacts/charlieBody. No task accepted or executed.
[bob] BOB: discovery and evaluation completed.
```

Stop the application using `Ctrl+C` and `docker compose down` from the
same directory. If you have an older manually run Yggdrasil instance,
stop it first to free port 8080.

**[Complete Docker setup, architecture and troubleshooting](experiments/jacamo-yggdrasil/docker/README.md)** ·
[JaCaMo project](experiments/jacamo-yggdrasil/) ·
[Compose specification](experiments/jacamo-yggdrasil/compose.yaml)

**Scope of the demonstration:** The bodies are static RDF resources in
Yggdrasil; Bob is an actual Jason agent running in JaCaMo. Bob discovers
and evaluates a *potential* collaborator; Charlie does **not** accept a
request or physically transport cargo. Goal matching currently recognizes
a specific SHACL pattern, rather than performing general-purpose planning.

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

The static website separates BodyWeb-defined terms from reused HMAS/WoT/SHACL/QUDT classes (including `td:InteractionAffordance`) and shows OWL class unions without listing anonymous RDF nodes as standalone resources.\n\nIt lets you navigate classes, properties and warehouse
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

## ✅ Validate the ontology, queries and browser

For local Python-based validation (independent of Docker):

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests
python scripts/show_results.py
```

Or show only one SAMOD scenario:

```bash
python scripts/show_results.py --scenario 1
python scripts/show_results.py --scenario 2
```

The tests parse Turtle, execute the 12 SPARQL queries and compare their
results to committed expected JSON. The Docker integration has a separate
GitHub Actions test that builds both images and checks that Bob finds all
three bodies and selects **only Charlie**.

## Other experiments

- [SHACL hypermedia navigation prototype (Python)](experiments/shacl-navigation/):
  a separate local HTTP RDF/SHACL example with a simulated Web action.
- [Yggdrasil + JaCaMo implementation details](experiments/jacamo-yggdrasil/README.md).

These experiments are prototypes, not claims of live multi-agent task
execution or general semantic reasoning.
