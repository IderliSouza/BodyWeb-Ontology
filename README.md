# BodyWeb

An ontology for representing the embodiment of autonomous agents on the Web.

BodyWeb explores how agents can identify and interpret other agents through their bodies, discover interaction opportunities and reason about potential cooperation. It reuses HMAS Core and W3C WoT Thing Description concepts. Development follows SAMOD.

## Explore the ontology and dataset online

**[Open the BodyWeb RDF Browser](https://iderlisouza.github.io/BodyWeb-Ontology/)**

The browser is a **hyperlink-based RDF resource explorer**, not a graph diagram. Select a class, property or individual to inspect its RDF statements, follow links to other resources, and view incoming references. It includes both the ontology and the warehouse dataset. The pages are generated from the Turtle files in this repository. Use the **English / Português / Français** selector in the header to change the interface language and supported descriptive text without changing RDF IRIs or source Turtle files.

For local generation and more details, see [RDF Browser documentation](RDF_BROWSER.md).

## Experimental: domain-linked semantic transport (branch only)

**[Explore the semantic transport experiment](experiments/semantic-transport/README.md)**

This branch adds an optional example combining BodyWeb with industrial domain vocabularies (SAREF, SOSA, SAREF4INMA and QUDT). A single 15 kg box moves between two workspaces. SPARQL ASK queries verify conditions against explicit RDF snapshots before and after the task, with automated counterexample tests. The original ontology, warehouse dataset and SAMOD files remain unchanged.

## Repository

- [Ontology](ontology/bodyweb.ttl)
- [Warehouse dataset](examples/warehouse.ttl)
- **Scenario 1 — Warehouse observation:** [scenario, competency questions and glossary](samod/scenario-01/scenario.md) · [conceptual diagram](samod/scenario-01/diagram.md)
- **Scenario 2 — Analysing agents:** [scenario, competency questions and glossary](samod/scenario-02/scenario.md) · [conceptual diagram](samod/scenario-02/diagram.md)
- [Modeling decisions and limitations](docs/modeling-decisions.md)

## Install and validate

Create a virtual environment (recommended on Linux) and install dependencies:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Run the automated validation:

```sh
python -m unittest discover -s tests
```

## Show competency-question results

The tests intentionally show only pass/fail. To **display the actual SPARQL query results**, use:

```sh
python scripts/show_results.py
```

This prints the results of all 12 competency questions, grouped by scenario, with a `PASS` or `MISMATCH` indicator relative to the stored expected results.

To display just one scenario:

```sh
python scripts/show_results.py --scenario 1
python scripts/show_results.py --scenario 2
```

The example output uses `ex:` prefixes instead of long warehouse IRIs.

Tests parse the Turtle files and compare the 12 SPARQL queries against explicit expected results. They do not establish OWL consistency with imported ontologies or actual agent interoperability.
