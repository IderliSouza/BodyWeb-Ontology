#!/usr/bin/env python3
"""Real HTTP RDF navigation and SHACL Core checks; no SPARQL constraints.

Run: python experiments/shacl-navigation/demo.py
     python experiments/shacl-navigation/demo.py --after
     python experiments/shacl-navigation/demo.py --overweight
     python experiments/shacl-navigation/demo.py --serve
"""
from __future__ import annotations

import argparse
import json
from decimal import Decimal
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from html import escape as html_escape
from urllib.parse import urlsplit
from pathlib import Path
from threading import Thread
from urllib.request import Request, urlopen

from rdflib import BNode, Graph, Literal, Namespace, RDF, URIRef, XSD
from pyshacl import validate

HERE = Path(__file__).resolve().parent
BASE = "http://127.0.0.1:8765/id/"
VOCAB_BASE = "http://127.0.0.1:8765/vocab/"
EX = Namespace(BASE)
BW = Namespace("https://w3id.org/bodyWeb/")
HMAS = Namespace("https://purl.org/hmas/")
TD = Namespace("https://www.w3.org/2019/wot/td#")
DEMO = Namespace("http://127.0.0.1:8765/vocab/")
QUDT = Namespace("http://qudt.org/schema/qudt/")
UNIT = Namespace("http://qudt.org/vocab/unit/")
SH = Namespace("http://www.w3.org/ns/shacl#")
FOLLOW = {HMAS.contains, HMAS.exposesSignifier, BW.hasAbility,
          BW.recommendsContext, BW.signifies, BW.hasPrecondition,
          BW.hasPostcondition}

def world(after=False, overweight=False):
    g = Graph().parse(HERE / "world-before.ttl", format="turtle")
    g.parse(HERE / "shapes.ttl", format="turtle")
    g.parse(HERE / "vocab.ttl", format="turtle")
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

def render_html(g, node):
    """Human-friendly Linked Data view: every local subject, predicate and object is clickable."""
    rows = []
    for predicate, value in g.predicate_objects(node):
        def link(resource):
            uri = str(resource)
            if uri.startswith(BASE) or uri.startswith(VOCAB_BASE):
                return '<a href="' + html_escape(uri, quote=True) + '">' + html_escape(uri) + '</a>'
            return '<a href="' + html_escape(uri, quote=True) + '">' + html_escape(uri) + '</a>'
        if isinstance(value, URIRef):
            text_value = link(value)
        elif isinstance(value, BNode):
            details = resource_graph(g, value).serialize(format="turtle")
            text_value = "<pre>" + html_escape(details) + "</pre>"
        else:
            text_value = html_escape(str(value))
        rows.append("<tr><td>" + link(predicate) + "</td><td>" + text_value + "</td></tr>")
    title = html_escape(str(node))
    return ("""<!doctype html><html lang="en"><meta charset="utf-8">
<title>BodyWeb RDF browser</title>
<style>body{font:16px system-ui;margin:2em auto;max-width:1000px;padding:0 1em;color:#202936}
a{color:#145ac4}table{border-collapse:collapse;width:100%;overflow-wrap:anywhere}
td{padding:10px;border-bottom:1px solid #ddd;vertical-align:top}
td:first-child{width:45%}pre{white-space:pre-wrap}h1{font-size:1.3em}</style>
<h1>BodyWeb RDF resource</h1><p><a href="/id/warehouse">Warehouse entry point</a></p>
<p><strong>Resource:</strong> """ + title + """</p><table>""" +
"".join(rows) + """</table>
<p>For Turtle, use <code>curl -H 'Accept: text/turtle' URL</code>
or append <code>?format=turtle</code>.</p></html>""").encode("utf-8")

def handler_for(g):
    inbox = []  # Simulated message inbox, not autonomous transport.

    class Handler(BaseHTTPRequestHandler):
        def send_json(self, status_code, payload):
            data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status_code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_POST(self):
            if urlsplit(self.path).path != "/actions/send-message":
                self.send_error(404)
                return
            size_string = self.headers.get("Content-Length", "0")
            try:
                size = int(size_string)
                if not 0 < size <= 4096:
                    self.send_json(400, {"error": "Expected JSON body, 1..4096 bytes"})
                    return
                if self.headers.get("Content-Type", "").split(";")[0].strip() != "application/json":
                    self.send_json(415, {"error": "Expected application/json"})
                    return
                request_data = json.loads(self.rfile.read(size))
                if not isinstance(request_data, dict) or not isinstance(request_data.get("message"), str):
                    self.send_json(400, {"error": "Expected JSON object with message string"})
                    return
                message = request_data["message"].strip()
                if not 1 <= len(message) <= 512:
                    self.send_json(400, {"error": "Message must be 1..512 characters"})
                    return
                inbox.append(message)
                self.send_json(200, {
                    "status": "received_by_demo_inbox",
                    "recipient": str(EX.charlie),
                    "message": message,
                    "inboxCount": len(inbox),
                    "note": "Demonstration only: no transport execution or commitment."
                })
            except (ValueError, json.JSONDecodeError):
                self.send_json(400, {"error": "Invalid JSON request"})

        def do_GET(self):
            path = urlsplit(self.path).path
            if path == "/actions/send-message":
                self.send_json(200, {
                    "action": str(EX.SendMessage),
                    "description": "Simulated message inbox for Charlie.",
                    "invokeWith": "POST",
                    "contentType": "application/json",
                    "example": {"message": "Can you carry the fragile cargo?"},
                    "inboxCount": len(inbox),
                    "note": "GET only describes the action. No transport is performed."
                })
                return
            if path == "/":
                self.send_response(302)
                self.send_header("Location", "/id/warehouse")
                self.end_headers()
                return
            if not (path.startswith("/id/") or path.startswith("/vocab/")):
                self.send_error(404)
                return
            node = URIRef("http://127.0.0.1:8765" + path)
            if not any(g.triples((node, None, None))):
                self.send_error(404, "RDF resource has no local description")
                return
            # Default browser display is raw Turtle source, not a tabular HTML view.
            # Keep RDF media type for semantic clients requesting text/turtle.
            query = urlsplit(self.path).query
            if "format=html" in query:
                body = render_html(g, node)
                content_type = "text/html; charset=utf-8"
            else:
                body = resource_graph(g, node).serialize(format="turtle").encode("utf-8")
                accept = self.headers.get("Accept", "")
                content_type = ("text/turtle; charset=utf-8" if "text/turtle" in accept or "format=turtle" in query
                                else "text/plain; charset=utf-8")
            self.send_response(200)
            self.send_header("Content-Type", content_type)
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
        message_url = "http://127.0.0.1:8765/actions/send-message"
        with urlopen(message_url, timeout=5) as response:
            action_info = json.load(response)
        assert action_info["invokeWith"] == "POST"
        message_request = Request(
            message_url,
            data=json.dumps({"message": "Can you carry the fragile cargo?"}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST")
        with urlopen(message_request, timeout=5) as response:
            receipt = json.load(response)
        assert receipt["status"] == "received_by_demo_inbox"
        assert receipt["inboxCount"] == 1
        print("TD message endpoint:", receipt["status"], "(transport unchanged)")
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
