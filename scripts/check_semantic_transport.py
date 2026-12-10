#!/usr/bin/env python3
"""Evaluate conditions THROUGH BodyWeb: Body → Signifier → Affordance → Conditions.

Each condition resource carries a demo:askQuery literal in condition-checks.ttl.
Queries bind ?request dynamically (the user's concrete task); the BodyWeb
ontology and original warehouse dataset are never modified.
"""
from pathlib import Path
from rdflib import Graph, Literal, Namespace
from rdflib.namespace import RDF

ROOT = Path(__file__).resolve().parents[1]
DEMO_PATH = ROOT / "experiments" / "semantic-transport"
BW = Namespace("https://w3id.org/bodyWeb/")
HMAS = Namespace("https://purl.org/hmas/")
TD = Namespace("https://www.w3.org/2019/wot/td#")
DEMO = Namespace("https://example.org/bodyweb-semantic-transport/")


def load_snapshot(name):
    if name not in ("before", "after"):
        raise ValueError("snapshot must be 'before' or 'after'")
    graph = Graph()
    for path in (
        ROOT / "ontology" / "bodyweb.ttl",
        ROOT / "examples" / "warehouse.ttl",
        DEMO_PATH / "domain-links.ttl",
        DEMO_PATH / "condition-checks.ttl",
        DEMO_PATH / ("state-" + name + ".ttl"),
    ):
        graph.parse(path, format="turtle")
    return graph


def condition_results(graph, phase, request=DEMO.request01):
    """Return {condition IRI: bool}; return None on a broken RDF chain."""
    if phase not in ("preconditions", "postconditions"):
        raise ValueError("phase must be 'preconditions' or 'postconditions'")
    body = graph.value(request, DEMO.executor)
    affordance = graph.value(request, DEMO.affordance)
    if body is None or affordance is None or (affordance, RDF.type, TD.InteractionAffordance) not in graph:
        return None

    # An agent must own this body; the body must expose a signifier for precisely
    # the interaction affordance that the concrete request selects.
    if not any(
        (agent, BW.hasBody, body) in graph
        for agent in graph.subjects(RDF.type, HMAS.Agent)
    ):
        return None
    if (body, RDF.type, BW.Body) not in graph or not any(
        (signifier, RDF.type, HMAS.Signifier) in graph
        and (signifier, BW.signifies, affordance) in graph
        for signifier in graph.objects(body, HMAS.exposesSignifier)
    ):
        return None

    predicate = BW.hasPrecondition if phase == "preconditions" else BW.hasPostcondition
    manifest = DEMO.Precheck if phase == "preconditions" else DEMO.Postcheck
    advertised = set(graph.objects(affordance, predicate))
    expected = set(graph.objects(manifest, DEMO.checksCondition))
    if not expected or advertised != expected:
        return None
    results = {}
    for cond in sorted(advertised, key=str):
        if (cond, RDF.type, BW.Precondition if phase == "preconditions" else BW.Postcondition) not in graph:
            return None
        values = list(graph.objects(cond, DEMO.askQuery))
        if len(values) != 1 or not isinstance(values[0], Literal):
            return None
        results[cond] = bool(
            graph.query(str(values[0]), initBindings={"request": request}).askAnswer
        )
    return results


def verify(graph, condition):
    results = condition_results(graph, condition)
    return results is not None and all(results.values())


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
