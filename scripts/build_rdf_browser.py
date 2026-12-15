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
    "qudt": "http://qudt.org/schema/qudt/",
    "unit": "http://qudt.org/vocab/unit/",
    "dcterms": "http://purl.org/dc/terms/",
    "xsd": "http://www.w3.org/2001/XMLSchema#",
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
.usage-summary { font-size:.88rem; line-height:1.6; }
.usage-summary a { display:inline; }
.source-link { margin: .4rem 0 1rem; }
.external-group { margin-top:1.6rem; }
.no-assertions { color:#526074; }
section { scroll-margin-top:1rem; }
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


def display_object(value, graph, subjects, seen=None, from_resource=True):
    """Describe OWL unions and nested SHACL constraints without _: identifiers."""
    if not isinstance(value, BNode):
        return link(value, subjects, from_resource)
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
            options.append(display_object(member, graph, subjects, seen, from_resource))
            union = graph.value(union, RDF.rest)
            if union is None:
                break
        if options:
            return '<span class="expression">(' + ' <strong>OR</strong> '.join(options) + ')</span>'
    terms = []
    for predicate, obj in sorted(graph.predicate_objects(value), key=lambda x: (short(x[0]), short(x[1]))):
        if predicate == RDF.type and obj == OWL.Class:
            continue
        terms.append(link(predicate, subjects, from_resource) + " = " +
                     display_object(obj, graph, subjects, seen, from_resource))
    if terms:
        return '<span class="expression">[ ' + '; '.join(terms) + ' ]</span>'
    return '<span class="tag">[anonymous RDF node]</span>'


def vocabulary(term):
    """Origin labels are presentation metadata, not imported RDF assertions."""
    value = str(term)
    if value == "https://w3id.org/interactions/ontologies/signifiers/v1":
        return "Signifiers"
    for prefix, label in (("hmas", "HMAS"), ("td", "WoT TD"), ("sh", "SHACL"),
                          ("qudt", "QUDT"), ("unit", "QUDT"), ("dcterms", "Dublin Core"),
                          ("rdf", "RDF / RDFS / OWL"), ("rdfs", "RDF / RDFS / OWL"),
                          ("owl", "RDF / RDFS / OWL"), ("xsd", "XML Schema")):
        if value.startswith(PREFIXES[prefix]) or (prefix == "td" and
                value == "https://www.w3.org/2019/wot/td"):
            return label
    return "Other"


def local_term(term):
    return any(str(term).startswith(PREFIXES[p]) for p in ("bw", "ex"))


def nested_terms(graph, value, seen=None):
    """Find URI references through anonymous OWL lists and SHACL expressions."""
    if isinstance(value, URIRef):
        return {value}
    if isinstance(value, Literal):
        return {value.datatype} if value.datatype else set()
    seen = set() if seen is None else seen
    if not isinstance(value, BNode) or value in seen:
        return set()
    seen = seen | {value}
    result = set()
    for predicate, obj in graph.predicate_objects(value):
        result.add(predicate)
        result.update(nested_terms(graph, obj, seen))
    return result


def collect_usage(graph):
    """Index references by *named* root statement, even inside blank nodes."""
    usage = defaultdict(set)
    for subject in set(graph.subjects()):
        if not isinstance(subject, URIRef):
            continue
        for predicate, obj in graph.predicate_objects(subject):
            for term in {predicate} | nested_terms(graph, obj):
                usage[term].add((subject, predicate, obj))
    return usage


def statements_table(statements, graph, resources):
    rows = "".join(
        "<tr><td>" + link(s, resources, True) + "</td><td>" +
        link(p, resources, True) + "</td><td>" +
        display_object(o, graph, resources) + "</td></tr>"
        for s, p, o in sorted(statements, key=lambda t: tuple(short(x) for x in t))
    )
    return ('<table><thead><tr><th data-i18n="subject">Subject</th>'
            '<th data-i18n="predicate">Predicate</th><th data-i18n="object">Object</th>'
            '</tr></thead><tbody>' + rows + '</tbody></table>')


def usage_summary(term, usage, resources, limit=3):
    """Compact named-root links and a count; the resource page shows all evidence."""
    roots = sorted({s for s, _, _ in usage.get(term, ())}, key=short)
    if not roots:
        return "—"
    result = ", ".join(link(s, resources) for s in roots[:limit])
    if len(roots) > limit:
        result += ' <span class="tag">+' + str(len(roots) - limit) + '</span>'
    return '<div class="usage-summary">' + result + '</div>'



def page(title, body, resource=False):
    home = "../index.html" if resource else "index.html"
    css = "../assets/style.css" if resource else "assets/style.css"
    script = "../assets/i18n.js" if resource else "assets/i18n.js"
    return """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>""" + escape(title) + """ · BodyWeb RDF Browser</title>
<link rel="stylesheet" href='""" + css + """'><script src='""" + script + """' defer></script></head><body>
<header><a class="brand" href='""" + home + """'>BodyWeb · RDF Browser</a>
<nav><a data-i18n="navConnections" href='""" + home + """#connections'>Connections</a><a data-i18n="navOntology" href='""" + home + """#ontology'>Ontology</a><a data-i18n="navExternal" href='""" + home + """#external'>Reused vocabularies</a><a data-i18n="navDataset" href='""" + home + """#dataset'>Warehouse dataset</a><a data-i18n="navSource" href="https://github.com/IderliSouza/BodyWeb-Ontology">Source on GitHub</a>
<div class="language-control"><label data-i18n="language" for="rdf-language">Language</label><select id="rdf-language" aria-label="Language"><option value="en">English</option><option value="pt">Português</option><option value="fr">Français</option></select></div></nav>
</header><main>""" + body + "</main></body></html>"


def build(output):
    graphs = {}
    merged = Graph()
    for title, source in SOURCES:
        g = Graph().parse(source, format="turtle")
        graphs[title] = g
        merged += g

    named_subjects = {s for s in merged.subjects() if isinstance(s, URIRef)}
    usage = {title: collect_usage(graph) for title, graph in graphs.items()}
    referenced = set().union(*(set(index) for index in usage.values()))
    subjects = named_subjects | referenced
    external = {term for term in subjects if not local_term(term)}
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
        types = [o for p, o in outgoing if p == RDF.type]
        title = short(subject)
        rows = "".join("<tr><td>" + link(p, subjects, True) + "</td><td>" +
                       display_object(o, merged, subjects) + "</td></tr>" for p, o in outgoing)
        body = "<p><a data-i18n=\"back\" href='../index.html'>← All resources</a></p><h1>" + escape(title) + "</h1>"
        body += "<p class='iri'>" + escape(str(subject)) + "</p>"
        body += "<p>" + " ".join('<span class="pill">' + link(x, subjects, True) + "</span>" for x in types) + "</p>"
        if subject in external:
            body += ('<p class="tag"><span data-i18n="externalOrigin">Vocabulary</span>: ' +
                     escape(vocabulary(subject)) + '</p><p data-i18n="externalPageIntro">'
                     'This page shows how this external term is used in the local RDF. '
                     'It is not a declaration of the external ontology.</p>')
            body += ('<p class="source-link"><a data-i18n="canonical" href="' +
                     escape(str(subject), quote=True) +
                     '" target="_blank" rel="noopener noreferrer">Open canonical IRI ↗</a></p>')
        elif subject in named_subjects:
            body += "<p class='tag'><span data-i18n=\"sourceLabel\">Source</span>: " + escape(", ".join(sorted(origin[subject]))) + "</p>"
        else:
            body += '<p class="no-assertions" data-i18n="notDeclared">No local definition is asserted for this term.</p>' 
        if outgoing:
            body += "<h2><span data-i18n=\"outgoing\">Outgoing statements</span> (" + str(len(outgoing)) + ")</h2>"
            body += "<table><thead><tr><th data-i18n=\"predicate\">Predicate</th><th data-i18n=\"object\">Object</th></tr></thead><tbody>" + rows + "</tbody></table>"
        elif subject in external:
            body += '<p class="no-assertions" data-i18n="notDeclared">No local definition is asserted for this term.</p>'
        # These are actual root statements from the source graph, not inferred axioms.
        for source_title, key, heading in (("Ontology", "ontologyUsage", "Ontology connections"),
                                           ("Warehouse dataset", "datasetUsage", "Warehouse examples")):
            references = usage[source_title].get(subject, set())
            body += '<section id="' + key + '"><h2 data-i18n="' + key + '">' + heading + '</h2>'
            if references:
                body += statements_table(references, graphs[source_title], subjects)
            else:
                body += '<p class="no-assertions" data-i18n="noUsage">No references in this source.</p>'
            body += '</section>'
        (output / "resources" / (identifier(subject) + ".html")).write_text(page(title, body, True), encoding="utf-8")

    body = """<h1 data-i18n="heading">Browse BodyWeb RDF as Linked Data</h1>
<p data-i18n-html="introduction">Choose a resource below to inspect its RDF statements. Every local resource is a hyperlink:
follow <code>bw:hasBody</code>, <code>bw:hasAbility</code>, <code>bw:signifies</code>,
and other relations. The source Turtle files are not changed.</p>"""
    body += '<div class="stats"><span>' + str(len(subjects)) + ' <span data-i18n="resourcePages">resource pages</span></span><span>' + str(len(merged)) + ' <span data-i18n="distinctStatements">distinct RDF statements</span></span></div>'
    body += '<p><label data-i18n="filter" for="filter">Filter resources</label><input id="filter" type="search" data-i18n-placeholder="filterPlaceholder" placeholder="e.g. charlie, Body, Signifier" oninput="document.querySelectorAll(\'.resource\').forEach(x=>x.hidden=!x.textContent.toLowerCase().includes(this.value.toLowerCase()))"></p>'
    for title, anchor in (("Ontology", "ontology"),):
        resources = sorted({s for s in graphs[title].subjects() if isinstance(s, URIRef)}, key=short)
        body += '<section id="' + anchor + '"><h2><span data-i18n="' + anchor + '">' + escape(title) + "</span> (" + str(len(resources)) + ")</h2>"
        body += "<table><thead><tr><th data-i18n=\"resource\">Resource</th><th data-i18n=\"rdfType\">RDF type</th></tr></thead><tbody>"
        for s in resources:
            kinds = ", ".join(link(x, subjects) for x in sorted(set(merged.objects(s, RDF.type)), key=short)) or "—"
            body += '<tr class="resource"><td>' + link(s, subjects) + '</td><td>' + kinds + "</td></tr>"
        body += "</tbody></table></section>"
    # Formal cross-vocabulary links asserted by the ontology (including union members).
    ontology = graphs["Ontology"]
    bridges = []
    for subject in sorted({s for s in ontology.subjects() if isinstance(s, URIRef)}, key=short):
        for predicate, obj in ontology.predicate_objects(subject):
            if predicate in (RDFS.subClassOf, RDFS.domain, RDFS.range, OWL.disjointWith,
                             RDFS.seeAlso, OWL.imports, URIRef(PREFIXES["dcterms"] + "references")) and nested_terms(ontology, obj) & external:
                bridges.append((subject, predicate, obj))
    body += '<section id="connections"><h2 data-i18n="connectionsHeading">How BodyWeb connects to other vocabularies</h2>'
    body += '<p data-i18n="connectionsIntro">These are asserted ontology links. An OWL union is an alternative, not two independent domain or range assertions. References and imports are distinguished by their RDF predicates.</p>'
    # display_object produces links relative to resources/; make them index-relative.
    body += '<table><thead><tr><th data-i18n="subject">Subject</th><th data-i18n="predicate">Predicate</th><th data-i18n="object">Object</th></tr></thead><tbody>'
    for subject, predicate, obj in sorted(bridges, key=lambda t: tuple(short(x) for x in t)):
        rendered = display_object(obj, ontology, subjects, from_resource=False)
        body += '<tr><td>' + link(subject, subjects) + '</td><td>' + link(predicate, subjects) + '</td><td>' + rendered + '</td></tr>'
    body += '</tbody></table></section>'

    body += '<section id="external"><h2 data-i18n="externalHeading">Reused external terms</h2>'
    body += '<p data-i18n="externalIntro">Open a term to see its actual ontology references and warehouse uses, or follow its canonical IRI. No external ontology is copied or redefined.</p>'
    groups = defaultdict(list)
    for term in external:
        groups[vocabulary(term)].append(term)
    for group in ("HMAS", "WoT TD", "SHACL", "QUDT", "Signifiers", "Dublin Core",
                  "RDF / RDFS / OWL", "XML Schema", "Other"):
        if not groups[group]:
            continue
        body += '<h3 class="external-group">' + escape(group) + '</h3>'
        body += ('<table><thead><tr><th data-i18n="resource">Resource</th>'
                 '<th data-i18n="ontologyUsage">Ontology connections</th>'
                 '<th data-i18n="datasetUsage">Warehouse examples</th></tr></thead><tbody>')
        for term in sorted(groups[group], key=short):
            body += ('<tr class="resource"><td>' + link(term, subjects) + '</td><td>' +
                     usage_summary(term, usage["Ontology"], subjects) + '</td><td>' +
                     usage_summary(term, usage["Warehouse dataset"], subjects) + '</td></tr>')
        body += '</tbody></table>'
    body += '</section>'

    body += '<section id="dataset"><h2 data-i18n="dataset">Warehouse dataset</h2>'
    body += '<table><thead><tr><th data-i18n="resource">Resource</th><th data-i18n="rdfType">RDF type</th></tr></thead><tbody>'
    for term in sorted({x for x in graphs["Warehouse dataset"].subjects() if isinstance(x, URIRef)}, key=short):
        kinds = ", ".join(link(t, subjects) for t in sorted(set(merged.objects(term, RDF.type)), key=short)) or "—"
        body += '<tr class="resource"><td>' + link(term, subjects) + '</td><td>' + kinds + '</td></tr>'
    body += '</tbody></table></section>'
    body += "<p class='tag' data-i18n='externalNote'>External term pages summarize local references and link to their original IRIs. The source graphs are unchanged.</p><p class='tag' data-i18n='translationNote'>Only display text is translated; RDF IRIs, types, and original language tags remain unchanged.</p>"
    (output / "index.html").write_text(page("Home", body), encoding="utf-8")
    return len(subjects), len(merged)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=ROOT / "_site")
    args = parser.parse_args()
    count, statements = build(args.output)
    print(f"Generated {count} linked resource pages from {statements} RDF statements at {args.output}")
