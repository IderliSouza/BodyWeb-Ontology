# BodyWeb — Embodied Agents on the Web

BodyWeb is an OWL/RDF vocabulary to describe the Web embodiment of autonomous
agents: bodies, abilities, signifiers and advertised possibilities for autonomous
behavior or Web interaction. The research combines HMAS, W3C WoT Thing
Descriptions, SHACL and the SAMOD ontology-development method.

## Run the JaCaMo + Yggdrasil experiment (Docker)

This is the **supported executable multiagent proof of concept**. The project
runs Yggdrasil, JaCaMo/Jason, CArtAgO and Apache Jena SHACL; no host Java,
Gradle or Python is required.

```bash
git clone https://github.com/IderliSouza/BodyWeb-Ontology.git
cd BodyWeb-Ontology
git switch experiment/jacamo-yggdrasil
cd experiments/jacamo-yggdrasil
docker compose up --build
```

If you are already in the experiment branch, use `git pull` before rebuilding.

**Agent-owned dynamic Web bodies:** DockA starts with only `box01`, not
Bob's, Charlie's or David's body. This branch is a **minimal executable
SAMOD subset**: Bob, Charlie and David only, with the same ability and
signifier names, but without unimplemented cooperative transport or route
constraints. Each agent enters the local **JaCaMo**
workspace and publishes its own body RDF to Yggdrasil using HTTP POST.
Yggdrasil updates DockA's `hmas:contains` links. Bob excludes his own
supervisor body and discovers the two other published bodies through HTTP and evaluates the descriptions using **Java/Jena
SHACL inside a CArtAgO artifact**; the executable multiagent experiment does
not use Python for SHACL.

| Agent | Signifier | Capacity | Relevant context | Capacity | Goal match | Decision |
| --- | --- | ---: | :---: | :---: | :---: | --- |
| Bob | Supervisor (no candidate signifier) | — | — | — | — | Observer |
| **Charlie** | FragileTransportSignifier | 20 kg | yes | yes | yes | **Selected** |
| David | FastTransportSignifier | 20 kg | yes | yes | no | Not selected |

After selecting Charlie, Bob sends a **Jason `achieve` message**:
`transport_fragile_goods(box01, zone_b)`. Charlie activates the goal and
prints `CHARLIE: CHECK`. **No box is transported or commitment negotiated.**

```text
[bob] BOB: BODY PUBLISHED at http://localhost:8080/workspaces/DockA/artifacts/bobBody
[charlie] CHARLIE: BODY PUBLISHED at http://localhost:8080/workspaces/DockA/artifacts/charlieBody
[david] DAVID: BODY PUBLISHED at http://localhost:8080/workspaces/DockA/artifacts/davidBody
[bob] BOB: found 2 body resource(s).
[bob] BOB: candidate found: http://localhost:8080/workspaces/DockA/artifacts/charlieBody
[charlie] CHARLIE: CHECK — goal transport_fragile_goods triggered
```

Stop with `Ctrl+C` and `docker compose down` from the experiment folder.
Inspect the running Yggdrasil DockA at
http://localhost:8080/workspaces/DockA.

**Architectural boundary:** Yggdrasil is configured with its native HTTP
`join` route disabled. These agents join the JaCaMo workspace, then publish
artifacts through Yggdrasil's HTTP API. Bob publishes his own supervisor body but excludes it from candidate selection; he waits for two peer bodies
in this controlled demonstration; discovery is not yet a general event-driven
algorithm for an unknown population. Yggdrasil's additional operational
signifiers are filtered out when evaluating BodyWeb signifiers.

[Experiment documentation](experiments/jacamo-yggdrasil/README.md) ·
[Docker setup](experiments/jacamo-yggdrasil/docker/README.md) ·
[Compose specification](experiments/jacamo-yggdrasil/compose.yaml)

## Ontology and SAMOD design

- [BodyWeb ontology](ontology/bodyweb.ttl): classes, object properties and
  semantic relations. `bw:ObservableAffordance` is disjoint from the reused
  WoT `td:InteractionAffordance`.
- [Warehouse RDF dataset](examples/warehouse.ttl): independent **static
  SAMOD design example**, not the live Yggdrasil deployment.
- [Modeling decisions](docs/modeling-decisions.md): scope, semantics and limits.
- [Scenario 1 — Warehouse observation](samod/scenario-01/scenario.md)
  (3 competency questions).
- [Scenario 2 — Analysing agents](samod/scenario-02/scenario.md)
  (9 competency questions).

The SAMOD dataset and the executable experiment serve different purposes.
The 12 competency queries, their expected answers and the illustrative
SAMOD diagrams are **still actively validated** and have not been removed.

## Browse the static RDF model

[BodyWeb RDF Browser](https://iderlisouza.github.io/BodyWeb-Ontology/) is
generated from the OWL/Turtle ontology and SAMOD dataset. It is not a live
view of the Yggdrasil Docker container.

[Browser documentation](RDF_BROWSER.md)

## Tests and other tools

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m unittest discover -s tests
python scripts/show_results.py
```

Python remains in use **only** for the independently maintained ontology,
SPARQL competency-query and static RDF-browser tooling. The old standalone
Python `shacl-navigation` prototype and its CI workflow were removed after
its core discovery/SHACL functionality had been superseded by JaCaMo/Jena.

Relevant GitHub Actions workflows:
- `validate.yml`: OWL/Turtle, SAMOD queries, browser regression tests.
- `rdf-browser-pages.yml`: static RDF browser publication.
- `jacamo-yggdrasil.yml`: Java compilation and environment checks.
- `jacamo-yggdrasil-docker.yml`: end-to-end Docker validation.

The executable example is a research proof of concept: SHACL capacity and
context checking is implemented, while checking goal compatibility uses a
specific RDF/SHACL pattern, not a general planner. Completing a real transport
is outside its current scope.
