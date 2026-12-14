#!/usr/bin/env python3
"""Real HTTP RDF navigation and SHACL Core checks; no SPARQL constraints.

Run: python experiments/shacl-navigation/demo.py
     python experiments/shacl-navigation/demo.py --after
     python experiments/shacl-navigation/demo.py --overweight
     python experiments/shacl-navigation/demo.py --serve
"""
from __future__ import annotations

import argparse
from decimal import Decimal
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.request import Request, urlopen

from rdflib import BNode, Graph, Literal, Namespace, RDF, URIRef, XSD
from pyshacl import validate

HERE = Path(__file__).resolve().parent
BASE = "http://127.0.0.1:8765/id/"
EX = Namespace(BASE)
BW = Namespace("https://w3id.org/bodyWeb/")
HMAS = Namespace("https://purl.org/hmas/")
TD = Namespace("https://www.w3.org/2019/wot/td#")
DEMO = Namespace("https://example.org/bodyweb-demo/")
QUDT = Namespace("http://qudt.org/schema/qudt/")
UNIT = Namespace("http://qudt.org/vocab/unit/")
SH = Namespace("http://www.w3.org/ns/shacl#")
FOLLOW = {HMAS.contains, HMAS.exposesSignifier, BW.hasAbility,
          BW.recommendsContext, BW.signifies, BW.hasPrecondition,
          BW.hasPostcondition}

def world(after=False, overweight=False):
    g = Graph().parse(HERE / "world-before.ttl", format="turtle")
    g.parse(HERE / "shapes.ttl", format="turtle")
    if after:
        g.remove((EX.DockA, HMAS.contains, EX.box01))
        g.add((EX.ZoneB, HMAS.contains, EX.box01))
        g.remove((EX.box01, DEMO.awaitingTransport, Literal(True)))
        g.add((EX.box01, DEMO.awaitingTransport, Literal(False)))
    if overweight:
        mass = g.value(EX.box01, DEMO.mass)
        g.set((mass, QUDT.numericValue, Literal(25.0)))
    return g

def resource_graph(g, node):
    """Serve the named RDF resource plus recursively attached blank-node descriptions."""
    fragment = Graph()
    pending, visited = [node], set()
    while pending:
        subject = pending.pop()
        if subject in visited:
            continue
        visited.add(subject)
        for p, obj in g.predicate_objects(subject):
            fragment.add((subject, p, obj))
            if isinstance(obj, BNode):
                pending.append(obj)
    return fragment

def handler_for(g):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if not self.path.startswith("/id/"):
                self.send_error(404)
                return
            node = URIRef("http://127.0.0.1:8765" + self.path)
            if not any(g.triples((node, None, None))):
                self.send_error(404)
                return
            body = resource_graph(g, node).serialize(format="turtle").encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/turtle; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        def log_message(self, fmt, *args):
            pass
    return Handler

def crawl(start):
    """HTTP GET each RDF resource; follow only named hypermedia predicates."""
    result = Graph()
    pending, visited = [start], set()
    while pending:
        uri = pending.pop(0)
        if uri in visited:
            continue
        visited.add(uri)
        with urlopen(Request(str(uri), headers={"Accept": "text/turtle"}), timeout=5) as response:
            document = Graph().parse(data=response.read(), format="turtle")
        result += document
        print("GET", uri)
        for _, p, obj in document.triples((uri, None, None)):
            if p in FOLLOW and isinstance(obj, URIRef) and str(obj).startswith(BASE):
                if obj not in visited:
                    pending.append(obj)
    return result, visited

def check(data, shape_graph, shape, focus):
    """Validate exactly one discovered SHACL shape against a chosen focus node."""
    selected = resource_graph(shape_graph, shape)
    selected.add((shape, SH.targetNode, focus))
    conforms, _, report = validate(data_graph=data, shacl_graph=selected,
                                    inference="none", advanced=False)
    return bool(conforms), report

def numeric_kg(g, subject, prop):
    q = g.value(subject, prop)
    if q is None or g.value(q, QUDT.unit) != UNIT.KiloGM:
        raise ValueError(f"Missing kg quantity for {subject} / {prop}")
    number = g.value(q, QUDT.numericValue)
    if number is None:
        raise ValueError(f"Missing QUDT numericValue: {q}")
    return Decimal(str(number))

def build_assessment(g, body, cargo, destination):
    """Explicit local projection: SHACL Core cannot join two arbitrary RDF paths."""
    abilities = list(g.objects(body, BW.hasAbility))
    capacities = [numeric_kg(g, a, DEMO.payloadCapacity) for a in abilities
                  if g.value(a, DEMO.payloadCapacity) is not None]
    if not capacities:
        raise ValueError("Body has no declared carrying capacity")
    source = next((w for w in g.subjects(HMAS.contains, cargo)
                   if (w, RDF.type, HMAS.Workspace) in g), None)
    if source is None:
        raise ValueError("Cargo has no discovered workspace")
    a = BNode()
    g.add((a, DEMO.executor, body))
    g.add((a, DEMO.cargo, cargo))
    g.add((a, DEMO.destination, destination))
    g.add((a, DEMO.currentWorkspace, source))
    g.add((a, DEMO.cargoMassKg,
           Literal(numeric_kg(g, cargo, DEMO.mass), datatype=XSD.decimal)))
    g.add((a, DEMO.capacityKg,
           Literal(max(capacities), datatype=XSD.decimal)))
    return a

def run(after=False, overweight=False):
    source_graph = world(after, overweight)
    server = ThreadingHTTPServer(("127.0.0.1", 8765), handler_for(source_graph))
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        g, visited = crawl(EX.warehouse)
        body = next(g.objects(EX.DockA, HMAS.contains), None)
        bodies = [n for n in g.objects(EX.DockA, HMAS.contains)
                  if (n, RDF.type, BW.Body) in g]
        assert len(bodies) == 1, "Expected exactly one body in DockA"
        body = bodies[0]
        cargo = EX.box01  # Bob's selected item from workspace; not stored on Charlie.
        signifier = g.value(body, HMAS.exposesSignifier)
        affordances = list(g.objects(signifier, BW.signifies))
        observable = next(x for x in affordances if (x, RDF.type, BW.ObservableAffordance) in g)
        context = g.value(signifier, BW.recommendsContext)
        pre = g.value(observable, BW.hasPrecondition)
        posts = list(g.objects(observable, BW.hasPostcondition))
        assert context in visited and pre in visited and all(x in visited for x in posts)
        assessment = build_assessment(g, body, cargo, EX.ZoneB)
        results = {
            "context": check(g, g, context, cargo)[0],
            "precondition": check(g, g, pre, assessment)[0],
            "at_destination": check(g, g, EX.GoodsAtDestination, assessment)[0],
            "undamaged": check(g, g, EX.GoodsUndamaged, assessment)[0]
        }
        print("Discovered:", body, signifier, observable)
        print("Validation:", results)
        assert results["context"] is (not after)
        assert results["precondition"] is (not overweight)
        assert results["at_destination"] is after
        assert results["undamaged"] is True
        print("PASS: actual HTTP traversal and SHACL Core validations")
        return results
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=3)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--after", action="store_true", help="Simulate delivery to ZoneB")
    parser.add_argument("--overweight", action="store_true", help="Simulate 25 kg cargo")
    parser.add_argument("--serve", action="store_true", help="Serve Turtle at /id/<resource>")
    args = parser.parse_args()
    if args.serve:
        server = ThreadingHTTPServer(("127.0.0.1", 8765),
                                     handler_for(world(args.after, args.overweight)))
        print("RDF resources at " + BASE + "warehouse")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            server.server_close()
    else:
        run(args.after, args.overweight)

if __name__ == "__main__":
    main()
