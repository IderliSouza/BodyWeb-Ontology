# BodyWeb

An ontology for representing the embodiment of autonomous agents on the Web.

BodyWeb explores how agents can identify and interpret other agents through their bodies, discover interaction opportunities and reason about potential cooperation. It reuses HMAS Core and W3C WoT Thing Description concepts. Development follows SAMOD.

## Repository

- [Ontology](ontology/bodyweb.ttl)
- [Warehouse dataset](examples/warehouse.ttl)
- [Scenario 1](samod/scenario-01/scenario.md) and [competency questions](samod/scenario-01/competency-questions.md)
- [Scenario 2](samod/scenario-02/scenario.md) and [competency questions](samod/scenario-02/competency-questions.md)
- [Modeling decisions and limitations](docs/modeling-decisions.md)

## Validation

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests
```

Tests parse both Turtle files and compare the 12 SPARQL queries against explicit expected results. They do not establish OWL consistency with imported ontologies or actual agent interoperability.

## Status

Research in progress. License not yet specified.
