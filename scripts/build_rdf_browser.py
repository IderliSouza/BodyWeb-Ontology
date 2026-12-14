#!/usr/bin/env python3
"""Build a static, hyperlink-based RDF resource browser from BodyWeb Turtle files.

Only local static HTML files are created; the ontology and dataset are read-only.
Usage: python scripts/build_rdf_browser.py --output _site
"""
import argparse
from collections import defaultdict
from hashlib import sha256
from html import escape
from pathlib import Path
from urllib.parse import quote

from rdflib import BNode, Graph, Literal, URIRef
from rdflib.namespace import OWL, RDF, RDFS

ROOT = Path(__file__).resolve().parents[1]
SOURCES = (
    ("Ontology", ROOT / "ontology" / "bodyweb.ttl"),
    ("Warehouse dataset", ROOT / "examples" / "warehouse.ttl"),
)
PREFIXES = {
    "bw": "https://w3id.org/bodyWeb/",
    "ex": "https://example.org/warehouse/",
    "hmas": "https://purl.org/hmas/",
    "td": "https://www.w3.org/2019/wot/td#",
    "rdf": str(RDF),
    "rdfs": str(RDFS),
    "owl": str(OWL),
    "sh": "http://www.w3.org/ns/shacl#",
}

STYLE = """
:root { color-scheme:light; font-family:system-ui,-apple-system,Segoe UI,sans-serif; }
* { box-sizing:border-box; }
body { margin:0; color:#192638; background:#f6f8fb; line-height:1.55; }
header { background:#182b45; color:#fff; padding:1.2rem max(1.2rem,calc((100vw - 1060px)/2)); }
header a { color:#eff6ff; text-decoration:none; }
header .brand { font-weight:750; font-size:1.3rem; }
header nav { display:flex; flex-wrap:wrap; gap:1.2rem; margin-top:.5rem; align-items:center; }
.language-control { display:flex; gap:.45rem; align-items:center; margin-left:auto; }
.language-control select { background:#fff; color:#192638; border:1px solid #b5c5d7; border-radius:6px; padding:.25rem .4rem; font-size:.95rem; }
.language-control label { font-size:.88rem; }
main { max-width:1100px; margin:auto; padding:1.5rem 1rem 4rem; }
a { color:#155fbd; overflow-wrap:anywhere; }
a:hover { text-decoration:underline; }
table { border-collapse:collapse; width:100%; background:#fff; margin:1rem 0 2rem; }
th,td { padding:.65rem .85rem; text-align:left; border-bottom:1px solid #e3e8ef; vertical-align:top; }
th { background:#edf2f8; }
tr:hover td { background:#f7fbff; }
code, .iri { font-family:ui-monospace,SFMono-Regular,Consolas,monospace; overflow-wrap:anywhere; }
.iri { color:#526074; font-size:.82rem; }
.pill { display:inline-block; padding:.13rem .5rem; border-radius:999px; background:#e9f1fb; font-size:.8rem; color:#334b6e; }
.tag { color:#738094; font-size:.8rem; }
.expression { background:#edf2f8; padding:.25rem .4rem; border-radius:5px; }\n.card { padding:1.2rem; border:1px solid #dde5ed; border-radius:10px; background:#fff; }
.stats { display:flex; gap:1rem; flex-wrap:wrap; margin-bottom:1rem; }
.stats span { background:#e6edf6; padding:.35rem .7rem; border-radius:6px; }
#filter { width:100%; padding:.75rem; border:1px solid #b5c5d7; border-radius:8px; font-size:1rem; }
td:last-child { min-width:28%; }
@media(max-width:680px) { th,td { padding:.45rem; font-size:.86rem; } }
"""

def identifier(term):
    return sha256(term.n3().encode("utf-8")).hexdigest()[:20]


def short(term):
    if isinstance(term, URIRef):
        value = str(term)
        for prefix, namespace in sorted(PREFIXES.items(), key=lambda p: -len(p[1])):
            if value.startswith(namespace):
                return prefix + ":" + value[len(namespace):]
        return value
    if isinstance(term, BNode):
        return "_:" + str(term)
    if isinstance(term, Literal):
        value = str(term)
        if term.language:
            return value + " @" + term.language
        if term.datatype and str(term.datatype) != "http://www.w3.org/2001/XMLSchema#string":
            return value + " ^^" + short(term.datatype)
        return value
    return str(term)


def link(term, subjects, from_resource=False):
    label = escape(short(term))
    if isinstance(term, (URIRef, BNode)) and term in subjects:
        prefix = "" if from_resource else "resources/"
        return '<a href="' + prefix + identifier(term) + '.html"><code>' + label + '</code></a>'
    if isinstance(term, URIRef):
        return '<a href="' + escape(str(term), quote=True) + '" rel="noopener noreferrer" target="_blank"><code>' + label + '</code></a> <span class="tag">external</span>'
    return '<span class="rdf-literal">' + label + '</span>'


def display_object(value, graph, subjects, seen=None):
    """Describe OWL unions and nested SHACL constraints without _: identifiers."""
    if not isinstance(value, BNode):
        return link(value, subjects, True)
    seen = set() if seen is None else seen
    if value in seen:
        return '<span class="tag">[recursive reference]</span>'
    seen = seen | {value}
    union = graph.value(value, OWL.unionOf)
    if union is not None:
        options = []
        list_seen = set()
        while union != RDF.nil and union not in list_seen:
            list_seen.add(union)
            member = graph.value(union, RDF.first)
            if member is None:
                break
            options.append(display_object(member, graph, subjects, seen))
            union = graph.value(union, RDF.rest)
            if union is None:
                break
        if options:
            return '<span class="expression">(' + ' <strong>OR</strong> '.join(options) + ')</span>'
    terms = []
    for predicate, obj in sorted(graph.predicate_objects(value), key=lambda x: (short(x[0]), short(x[1]))):
        if predicate == RDF.type and obj == OWL.Class:
            continue
        terms.append(escape(short(predicate)) + " = " +
                     display_object(obj, graph, subjects, seen))
    if terms:
        return '<span class="expression">[ ' + '; '.join(terms) + ' ]</span>'
    return '<span class="tag">[anonymous RDF node]</span>'


def page(title, body, resource=False):
    home = "../index.html" if resource else "index.html"
    css = "../assets/style.css" if resource else "assets/style.css"
    script = "../assets/i18n.js" if resource else "assets/i18n.js"
    return """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>""" + escape(title) + """ · BodyWeb RDF Browser</title>
<link rel="stylesheet" href='""" + css + """'><script src='""" + script + """' defer></script></head><body>
<header><a class="brand" href='""" + home + """'>BodyWeb · RDF Browser</a>
<nav><a data-i18n="navOntology" href='""" + home + """#ontology'>Ontology</a><a data-i18n="navExternal" href='""" + home + """#external'>Reused vocabularies</a><a data-i18n="navDataset" href='""" + home + """#dataset'>Warehouse dataset</a><a data-i18n="navSource" href="https://github.com/IderliSouza/BodyWeb-Ontology">Source on GitHub</a>
<div class="language-control"><label data-i18n="language" for="rdf-language">Language</label><select id="rdf-language" aria-label="Language"><option value="en">English</option><option value="pt">Português</option><option value="fr">Français</option></select></div></nav>
</header><main>""" + body + "</main></body></html>"


def build(output):
    graphs = {}
    merged = Graph()
    for title, source in SOURCES:
        g = Graph().parse(source, format="turtle")
        graphs[title] = g
        merged += g

    subjects = {s for s in merged.subjects() if isinstance(s, URIRef)}
    origin = defaultdict(set)
    for title, graph in graphs.items():
        for subject in graph.subjects():
            origin[subject].add(title)

    output.mkdir(parents=True, exist_ok=True)
    (output / "resources").mkdir(exist_ok=True)
    (output / "assets").mkdir(exist_ok=True)
    (output / ".nojekyll").write_text("", encoding="utf-8")
    (output / "assets" / "style.css").write_text(STYLE, encoding="utf-8")
    (output / "assets" / "i18n.js").write_text((ROOT / "scripts" / "rdf_browser_i18n.js").read_text(encoding="utf-8"), encoding="utf-8")

    for subject in sorted(subjects, key=short):
        outgoing = sorted(merged.predicate_objects(subject), key=lambda x: (short(x[0]), short(x[1])))
        incoming = sorted(merged.subject_predicates(subject), key=lambda x: (short(x[1]), short(x[0])))
        types = [short(o) for _, o in outgoing if _ == RDF.type]
        title = short(subject)
        rows = "".join("<tr><td>" + link(p, subjects, True) + "</td><td>" +
                       display_object(o, merged, subjects) + "</td></tr>" for p, o in outgoing)
        backlinks = "".join("<tr><td>" + link(s, subjects, True) + "</td><td>" +
                            link(p, subjects, True) + "</td></tr>" for s, p in incoming)
        body = "<p><a data-i18n=\"back\" href='../index.html'>← All resources</a></p><h1>" + escape(title) + "</h1>"
        body += "<p class='iri'>" + escape(str(subject)) + "</p>"
        body += "<p>" + " ".join('<span class="pill">' + escape(x) + "</span>" for x in types) + "</p>"
        body += "<p class='tag'><span data-i18n=\"sourceLabel\">Source</span>: " + escape(", ".join(sorted(origin[subject]))) + "</p>"
        body += "<h2><span data-i18n=\"outgoing\">Outgoing statements</span> (" + str(len(outgoing)) + ")</h2>"
        body += "<table><thead><tr><th data-i18n=\"predicate\">Predicate</th><th data-i18n=\"object\">Object</th></tr></thead><tbody>" + rows + "</tbody></table>"
        body += "<h2><span data-i18n=\"incoming\">Incoming statements</span> (" + str(len(incoming)) + ")</h2>"
        body += "<table><thead><tr><th data-i18n=\"subject\">Subject</th><th data-i18n=\"predicate\">Predicate</th></tr></thead><tbody>" + backlinks + "</tbody></table>" if incoming else "<p data-i18n=\"noIncoming\">No incoming statements in these local files.</p>"
        (output / "resources" / (identifier(subject) + ".html")).write_text(page(title, body, True), encoding="utf-8")

    body = """<h1 data-i18n="heading">Browse BodyWeb RDF as Linked Data</h1>
<p data-i18n-html="introduction">Choose a resource below to inspect its RDF statements. Every local resource is a hyperlink:
follow <code>bw:hasBody</code>, <code>bw:hasAbility</code>, <code>bw:signifies</code>,
and other relations. The source Turtle files are not changed.</p>"""
    body += '<div class="stats"><span>' + str(len(subjects)) + ' <span data-i18n="resourcePages">resource pages</span></span><span>' + str(len(merged)) + ' <span data-i18n="distinctStatements">distinct RDF statements</span></span></div>'
    body += '<p><label data-i18n="filter" for="filter">Filter resources</label><input id="filter" type="search" data-i18n-placeholder="filterPlaceholder" placeholder="e.g. charlie, Body, Signifier" oninput="document.querySelectorAll(\'.resource\').forEach(x=>x.hidden=!x.textContent.toLowerCase().includes(this.value.toLowerCase()))"></p>'
    for title, anchor in (("Ontology", "ontology"), ("Warehouse dataset", "dataset")):
        resources = sorted({s for s in graphs[title].subjects() if isinstance(s, URIRef)}, key=short)
        body += '<section id="' + anchor + '"><h2><span data-i18n="' + anchor + '">' + escape(title) + "</span> (" + str(len(resources)) + ")</h2>"
        body += "<table><thead><tr><th data-i18n=\"resource\">Resource</th><th data-i18n=\"rdfType\">RDF type</th></tr></thead><tbody>"
        for s in resources:
            kinds = ", ".join(sorted({short(x) for x in merged.objects(s, RDF.type)})) or "—"
            body += '<tr class="resource"><td>' + link(s, subjects) + '</td><td>' + escape(kinds) + "</td></tr>"
        body += "</tbody></table></section>"
    # External imported/reused classes are intentionally listed separately.
    # We do not invent owl:Class declarations in the BodyWeb ontology.
    reused = [
        ("td:Thing", "https://www.w3.org/2019/wot/td#Thing", "WoT TD"),
        ("td:InteractionAffordance", "https://www.w3.org/2019/wot/td#InteractionAffordance", "WoT TD"),
        ("td:ActionAffordance", "https://www.w3.org/2019/wot/td#ActionAffordance", "WoT TD"),
        ("td:PropertyAffordance", "https://www.w3.org/2019/wot/td#PropertyAffordance", "WoT TD"),
        ("td:EventAffordance", "https://www.w3.org/2019/wot/td#EventAffordance", "WoT TD"),
        ("hmas:Agent", "https://purl.org/hmas/Agent", "HMAS"),
        ("hmas:Artifact", "https://purl.org/hmas/Artifact", "HMAS"),
        ("hmas:ResourceProfile", "https://purl.org/hmas/ResourceProfile", "HMAS"),
        ("hmas:Signifier", "https://purl.org/hmas/Signifier", "HMAS"),
        ("hmas:Workspace", "https://purl.org/hmas/Workspace", "HMAS"),
        ("sh:NodeShape", "http://www.w3.org/ns/shacl#NodeShape", "SHACL"),
        ("qudt:QuantityValue", "http://qudt.org/schema/qudt/QuantityValue", "QUDT")
    ]
    body += '<section id="external"><h2 data-i18n="externalHeading">Reused external classes</h2>'
    body += '<p data-i18n="externalIntro">External vocabulary terms referenced by BodyWeb, not declared as BodyWeb classes.</p>'
    body += '<table><thead><tr><th data-i18n="resource">Resource</th><th data-i18n="externalOrigin">Vocabulary</th></tr></thead><tbody>'
    for name, uri, origin_label in reused:
        body += '<tr class="resource"><td><a href="' + escape(uri, quote=True) + '" target="_blank" rel="noopener noreferrer"><code>' + escape(name) + '</code></a></td><td>' + escape(origin_label) + '</td></tr>'
    body += '</tbody></table></section>'
    body += "<p class='tag' data-i18n='externalNote'>External IRIs link to their original addresses; these might not have human-readable pages. Local IRIs always open an internal resource page.</p><p class='tag' data-i18n='translationNote'>Only display text is translated; RDF IRIs, types, and original language tags remain unchanged.</p>"
    (output / "index.html").write_text(page("Home", body), encoding="utf-8")
    return len(subjects), len(merged)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=ROOT / "_site")
    args = parser.parse_args()
    count, statements = build(args.output)
    print(f"Generated {count} linked resource pages from {statements} RDF statements at {args.output}")
