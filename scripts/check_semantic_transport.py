#!/usr/bin/env python3
"""Verify one experimental, domain-linked transport request using SPARQL ASK."""
from pathlib import Path
from rdflib import Graph

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "experiments" / "semantic-transport"


def load_snapshot(name):
    if name not in ("before", "after"):
        raise ValueError("snapshot must be 'before' or 'after'")
    graph = Graph()
    for path in (
        ROOT / "ontology" / "bodyweb.ttl",
        ROOT / "examples" / "warehouse.ttl",
        DEMO / "domain-links.ttl",
        DEMO / ("state-" + name + ".ttl"),
    ):
        graph.parse(path, format="turtle")
    return graph


def verify(graph, condition):
    if condition not in ("preconditions", "postconditions"):
        raise ValueError("condition must be 'preconditions' or 'postconditions'")
    query = (DEMO / "queries" / ("check-" + condition + ".rq")).read_text(encoding="utf-8")
    return bool(graph.query(query).askAnswer)


def main():
    before, after = load_snapshot("before"), load_snapshot("after")
    checks = [
        ("Before: preconditions satisfied", verify(before, "preconditions"), True),
        ("Before: postconditions not yet satisfied", verify(before, "postconditions"), False),
        ("After: postconditions satisfied", verify(after, "postconditions"), True),
    ]
    for name, actual, expected in checks:
        print(("%s" % ("PASS" if actual == expected else "FAIL")) + " — " + name + f" (ASK={actual})")
    return 0 if all(value == expected for _, value, expected in checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
