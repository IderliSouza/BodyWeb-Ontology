#!/usr/bin/env python3
"""Check that the REAL Yggdrasil HTTP API serves all BodyWeb demo resources."""
from urllib.request import Request, urlopen
from rdflib import Graph, Namespace, RDF, URIRef

BASE = "http://localhost:8080"
BW = Namespace("https://w3id.org/bodyWeb/")
HMAS = Namespace("https://purl.org/hmas/")
SH = Namespace("http://www.w3.org/ns/shacl#")
DEMO = Namespace(BASE + "/workspaces/warehouse/artifacts/vocabulary#")
DOCK = URIRef(BASE + "/workspaces/DockA")
BODY = URIRef(BASE + "/workspaces/DockA/artifacts/charlieBody")
BOX = URIRef(BASE + "/workspaces/DockA/artifacts/box01")

def load(path):
    uri = BASE + path
    with urlopen(Request(uri, headers={"Accept": "text/turtle"}), timeout=10) as r:
        content = r.read()
    graph = Graph().parse(data=content, format="turtle", publicID=uri)
    print("GET", uri, "=>", len(graph), "RDF statements")
    return graph

dock = load("/workspaces/DockA")
assert (DOCK, HMAS.contains, BODY) in dock, "DockA must link to CharlieBody"
assert (DOCK, HMAS.contains, BOX) in dock, "DockA must link to Box01"
body = load("/workspaces/DockA/artifacts/charlieBody")
assert (BODY, RDF.type, BW.Body) in body, "CharlieBody has bw:Body type"
signifier = body.value(BODY, HMAS.exposesSignifier)
assert signifier is not None, "A body must expose a signifier"
observable = next((o for o in body.objects(signifier, BW.signifies)
                   if (o, RDF.type, BW.ObservableAffordance) in body), None)
assert observable is not None, "Signifier must expose an ObservableAffordance"
pre = body.value(observable, BW.hasPrecondition)
assert (pre, RDF.type, SH.NodeShape) in body, "The precondition must be SHACL"
box = load("/workspaces/DockA/artifacts/box01")
assert (BOX, DEMO.mass, None) in box, "Cargo must publish mass in RDF"
vocab = load("/workspaces/warehouse/artifacts/vocabulary")
assert (DEMO.mass, None, None) in vocab, "Demo property must be dereferenceable"
print("PASS: real Yggdrasil RDF workspaces, artifacts, shapes, vocabulary")
