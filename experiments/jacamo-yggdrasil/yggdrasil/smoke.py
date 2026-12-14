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
DAVID = URIRef(BASE + "/workspaces/DockA/artifacts/davidBody")
ALICE = URIRef(BASE + "/workspaces/DockA/artifacts/aliceBody")
BOX = URIRef(BASE + "/workspaces/DockA/artifacts/box01")

def load(path):
    uri = BASE + path
    with urlopen(Request(uri, headers={"Accept": "text/turtle"}), timeout=10) as r:
        content = r.read()
    graph = Graph().parse(data=content, format="turtle", publicID=uri)
    print("GET", uri, "=>", len(graph), "RDF statements")
    return graph

dock = load("/workspaces/DockA")
# Dynamic Yggdrasil POST enriches DockA with #workspace -> #artifact links.
for agent_body in [BODY, DAVID, ALICE]:
    assert any(str(s).rstrip("#workspace") and
               str(s) in {str(DOCK), str(DOCK) + "#workspace"} and
               str(o) in {str(agent_body), str(agent_body) + "#artifact"}
               for s, o in dock.subject_objects(HMAS.contains)), (
               "DockA must link to dynamically published " + str(agent_body))
assert (DOCK, HMAS.contains, BOX) in dock, "DockA must link to Box01"
assert len(set(dock.objects(DOCK, HMAS.contains))) + len(set(dock.objects(URIRef(str(DOCK) + "#workspace"), HMAS.contains))) >= 4
for target in [BODY, DAVID, ALICE]:
    body = load("/" + str(target).split(BASE + "/", 1)[1])
    assert (target, RDF.type, BW.Body) in body
    agent_name = str(target).split("/")[-1].removesuffix("Body")
    assert str(body.value(target, DEMO.jasonAgentName)) == agent_name, "Wrong Jason recipient"
    signifiers = list(body.objects(target, HMAS.exposesSignifier))
    assert any(body.value(signifier, BW.recommendsContext) is not None
               and body.value(signifier, BW.signifies) is not None
               for signifier in signifiers), "Missing BodyWeb signifier"
    assert body.value(target, DEMO.jasonAgentName) is not None, "Each body must map to a live Jason recipient"
    signifier = body.value(target, HMAS.exposesSignifier)
    assert signifier is not None
    observable = next((o for o in body.objects(signifier, BW.signifies)
                       if (o, RDF.type, BW.ObservableAffordance) in body), None)
    assert observable is not None
    pre = body.value(observable, BW.hasPrecondition)
    assert (pre, RDF.type, SH.NodeShape) in body
    posts = {str(x).split("#")[-1] for x in body.objects(observable, BW.hasPostcondition)}
    assert ("GoodsAtDestination" in posts) == (target == BODY)

box = load("/workspaces/DockA/artifacts/box01")
assert (BOX, DEMO.mass, None) in box, "Cargo must publish mass in RDF"
vocab = load("/workspaces/warehouse/artifacts/vocabulary")
assert (DEMO.mass, None, None) in vocab, "Demo property must be dereferenceable"
print("PASS: real Yggdrasil RDF workspaces, artifacts, shapes, vocabulary")
