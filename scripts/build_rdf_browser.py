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
from shutil import copyfile

from rdflib import BNode, Graph, Literal, URIRef
from rdflib.namespace import OWL, RDF, RDFS

ROOT = Path(__file__).resolve().parents[1]
SOURCES = (
    ("Ontology", ROOT / "ontology" / "bodyweb.ttl"),
    ("Warehouse dataset", ROOT / "examples" / "warehouse.ttl"),
)
PREFIXES = {
    "bw": "https://iderlisouza.github.io/BodyWeb-Ontology/#",
    "ex": "https://example.org/warehouse/",
    "hmas": "https://purl.org/hmas/",
    "td": "https://www.w3.org/2019/wot/td#",
    "hctl": "https://www.w3.org/2019/wot/hypermedia#",
    "jsonschema": "https://www.w3.org/2019/wot/json-schema#",
    "rdf": str(RDF),
    "rdfs": str(RDFS),
    "owl": str(OWL),
    "sh": "http://www.w3.org/ns/shacl#",
    "qudt": "http://qudt.org/schema/qudt/",
    "sosa": "http://www.w3.org/ns/sosa/",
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
.hero { margin-bottom:2rem; }
.hero h1 { font-size:clamp(2rem,4vw,2.8rem); margin:.3rem 0 .6rem; letter-spacing:-.03em; }
.hero p { max-width:76ch; color:#526074; font-size:1.04rem; }
.concept-section { margin:2rem 0; }
.concept-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(240px,1fr)); gap:1rem; }
.term-card { background:#fff; border:1px solid #dce5ef; border-radius:9px; padding:1rem; min-width:0; }
.term-card h3 { margin:0 0 .4rem; font-size:1.06rem; }
.term-card p { margin:.35rem 0; }
.term-card .rdf-literal { font-size:.94rem; }
.reuse-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(235px,1fr)); gap:1rem; }
.reuse-grid h3 { margin:0 0 .6rem; }
.reuse-grid ul { padding-left:1.2rem; margin:.4rem 0; }
.reuse-grid li { margin:.3rem 0; }
details { border:1px solid #dde5ed; border-radius:8px; background:#fff; margin:1rem 0; padding:.7rem 1rem; }
details summary { cursor:pointer; font-weight:650; }
details table { margin-bottom:.3rem; }
.definition { font-size:1.1rem; max-width:85ch; }
.related-links { display:flex; flex-wrap:wrap; gap:.7rem 1.4rem; }
.secondary { margin-top:2rem; }
.table-scroll { overflow-x:auto; }

@media(max-width:680px) { th,td { padding:.45rem; font-size:.86rem; } }
"""

def identifier(term):
    # Stable, readable BodyWeb term pages also support direct site navigation.
    # Preserve hashed identifiers for anonymous and external RDF resources.
    if isinstance(term, URIRef):
        iri = str(term)
        namespace = PREFIXES["bw"]
        if iri.startswith(namespace):
            local = iri[len(namespace):]
            if local and local[0].isalpha() and local.isalnum() and local.isascii():
                return "bw-" + local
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
    for prefix, label in (("hmas", "HMAS"), ("td", "WoT TD"), ("hctl", "WoT Hypermedia Controls"),
                          ("jsonschema", "WoT JSON Schema"), ("sh", "SHACL"),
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


FORMAL_RELATIONS = {RDFS.subClassOf, RDFS.domain, RDFS.range, OWL.disjointWith}
CORE_EXTERNAL = {
    "HMAS": ("hmas:Agent", "hmas:Artifact", "hmas:ResourceProfile", "hmas:Workspace",
             "hmas:Signifier", "hmas:exposesSignifier", "hmas:contains"),
    "WoT TD": ("td:Thing", "td:InteractionAffordance"),
    "SHACL": ("sh:NodeShape",),
}
COMPLEMENTARY = ("td:ActionAffordance", "td:PropertyAffordance", "td:EventAffordance")


def expand(name):
    prefix, local = name.split(":", 1)
    return URIRef(PREFIXES[prefix] + local)


def ui(key, text, tag="span"):
    return '<' + tag + ' data-i18n="' + key + '">' + escape(text) + '</' + tag + '>'


def literal_description(graph, term):
    value = graph.value(term, RDFS.comment)
    return '<span class="rdf-literal">' + escape(str(value)) + '</span>' if value is not None else ""


def named_index(terms, graph, resources):
    rows = []
    for term in sorted(terms, key=short):
        kinds = ", ".join(link(x, resources) for x in sorted(set(graph.objects(term, RDF.type)), key=short)) or "—"
        rows.append('<tr class="resource"><td>' + link(term, resources) + '</td><td>' + kinds + '</td></tr>')
    return ('<div class="table-scroll"><table><thead><tr><th data-i18n="resource">Resource</th>'
            '<th data-i18n="rdfType">RDF type</th></tr></thead><tbody>' + "".join(rows) + '</tbody></table></div>')


def filter_input():
    return """<p><label data-i18n="filter" for="filter">Filter resources</label>
    <input id="filter" type="search" data-i18n-placeholder="filterPlaceholder"
    placeholder="e.g. charlie, Body, Signifier"
    oninput="document.querySelectorAll('.resource').forEach(x=>x.hidden=!x.textContent.toLowerCase().includes(this.value.toLowerCase()))"></p>"""


def relation_table(statements, graph, resources, from_resource=False):
    rows = "".join(
        "<tr><td>" + link(s, resources, from_resource) + "</td><td>" +
        link(p, resources, from_resource) + "</td><td>" +
        display_object(o, graph, resources, from_resource=from_resource) + "</td></tr>"
        for s, p, o in sorted(statements, key=lambda t: (short(t[0]), short(t[1]), short(t[2])))
    )
    return ('<div class="table-scroll"><table><thead><tr><th data-i18n="subject">Subject</th>'
            '<th data-i18n="predicate">Predicate</th><th data-i18n="object">Object</th>'
            '</tr></thead><tbody>' + rows + '</tbody></table></div>')


def details(key, heading, content, anchor=None):
    return '<details' + (' id="' + anchor + '"' if anchor else '') + '><summary>' + ui(key, heading) + '</summary>' + content + '</details>'


def concept_card(term, ontology, resources, is_class):
    anchor = str(term)[len(PREFIXES["bw"]):] if str(term).startswith(PREFIXES["bw"]) else ""
    body = '<article class="term-card" id="' + escape(anchor, quote=True) + '"><h3>' + link(term, resources) + '</h3>'
    description = literal_description(ontology, term)
    if description:
        body += '<p>' + description + '</p>'
    predicates = ((RDFS.subClassOf, "superclasses", "Superclasses"),) if is_class else (
        (RDFS.domain, "domain", "Domain"), (RDFS.range, "range", "Range"))
    for predicate, key, heading in predicates:
        objects = sorted(ontology.objects(term, predicate), key=short)
        if objects:
            body += '<p class="tag">' + ui(key, heading) + ': ' + ", ".join(
                display_object(o, ontology, resources, from_resource=False) for o in objects) + '</p>'
    return body + '</article>'



def page(title, body, resource=False):
    base = "../" if resource else ""
    home = base + "index.html"
    css = base + "assets/style.css"
    script = base + "assets/i18n.js"
    nav = (
        ("navOntology", "Ontology", home + "#ontology"),
        ("navConnections", "Connections", home + "#connections"),
        ("navExternal", "Reused vocabularies", home + "#external"),
        ("navExamples", "Examples", base + "dataset.html"),
        ("navAbout", "About", base + "about.html"),
    )
    links = "".join('<a data-i18n="' + key + '" href="' + href + '">' + text + '</a>'
                    for key, text, href in nav)
    return """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>""" + escape(title) + """ · BodyWeb RDF Browser</title>
<link rel="stylesheet" href='""" + css + """'><script src='""" + script + """' defer></script></head><body>
<header><a class="brand" href='""" + home + """'>BodyWeb · RDF Browser</a>
<nav>""" + links + """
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


    ontology = graphs["Ontology"]
    dataset = graphs["Warehouse dataset"]
    classes = {s for s in ontology.subjects(RDF.type, OWL.Class)
               if isinstance(s, URIRef) and str(s).startswith(PREFIXES["bw"])}
    properties = {s for s in ontology.subjects(RDF.type, OWL.ObjectProperty)
                  if isinstance(s, URIRef) and str(s).startswith(PREFIXES["bw"])}
    concepts = classes | properties
    core_external = {expand(name) for names in CORE_EXTERNAL.values() for name in names} & subjects
    complementary = {expand(name) for name in COMPLEMENTARY} & subjects
    ontology_iri = URIRef(PREFIXES["bw"])
    formal = {(s, p, o) for s in concepts for p, o in ontology.predicate_objects(s) if p in FORMAL_RELATIONS}
    # All named RDF resource URLs remain available. Technical and dataset pages are not
    # promoted into the conceptual navigation, and no new ontology assertions are made.
    for subject in sorted(subjects, key=short):
        title = short(subject)
        is_concept = subject in concepts
        is_reused = subject in core_external or subject in complementary
        is_main = is_concept or is_reused
        outgoing = sorted(merged.predicate_objects(subject), key=lambda x: (short(x[0]), short(x[1])))
        body = '<p><a data-i18n="back" href="../index.html">← Ontology overview</a></p><h1>' + escape(title) + '</h1>'
        # Canonical IRI is displayed as text; use the local browser for navigation.
        # Display the canonical RDF identifier, but navigate to the browser page.
        if isinstance(subject, URIRef) and str(subject).startswith(PREFIXES["bw"]):
            body += '<p class="iri"><a href="../index.html">' + escape(str(subject)) + '</a></p>'
        else:
            body += '<p class="iri">' + escape(str(subject)) + '</p>'
        if is_concept:
            body += '<p class="definition">' + literal_description(ontology, subject) + '</p>'
        elif subject in external:
            body += '<p class="tag">' + ui("externalOrigin", "Vocabulary") + ': ' + escape(vocabulary(subject)) + '</p>'
            body += ui("externalPageIntro", "This page shows how this external term is used in the local RDF. It is not a declaration of the external ontology.", "p")
            body += '<p><a data-i18n="canonical" href="' + escape(str(subject), quote=True) + '" target="_blank" rel="noopener noreferrer">Open canonical IRI ↗</a></p>'
        elif subject == ontology_iri:
            body += '<p><a href="../about.html" data-i18n="navAbout">About the ontology</a></p>'
        elif subject in named_subjects:
            body += '<p class="tag">' + ui("sourceLabel", "Source") + ': ' + escape(", ".join(sorted(origin[subject]))) + '</p>'
        else:
            body += ui("notDeclared", "No local definition is asserted for this term.", "p")

        # For concepts and reused structural terms, make ONLY actual formal axioms prominent.
        ontology_refs = usage["Ontology"].get(subject, set())
        if is_main:
            relations = {row for row in formal if row[0] == subject or row in ontology_refs}
            body += '<section id="ontologyUsage"><h2 data-i18n="formalRelations">Formal ontology relations</h2>'
            if relations:
                body += relation_table(relations, ontology, subjects, True)
            else:
                body += ui("noFormal", "No formal relation is asserted for this term in BodyWeb.", "p")
            body += '</section>'
            if subject == expand("bw:Body"):
                bodies = set(dataset.subjects(RDF.type, subject))
                structural_examples = {
                    (s, p, o) for s, p, o in dataset
                    if (p == expand("hmas:exposesSignifier") and s in bodies)
                    or (p == expand("hmas:contains") and o in bodies)
                }
                if structural_examples:
                    body += '<section><h2 data-i18n="structuralExamples">Structural examples</h2>'
                    body += ui("instanceDisclaimer", "These are illustrative dataset statements, not additional BodyWeb axioms.", "p")
                    body += '<p>' + ", ".join(link(p, subjects, True) for p in sorted({p for _, p, _ in structural_examples}, key=short)) + '</p>'
                    body += details("exampleStatements", "Show dataset statements", relation_table(structural_examples, dataset, subjects, True)) + '</section>'
            remaining = ontology_refs - relations
            if remaining:
                body += details("otherReferences", "Other ontology references", relation_table(remaining, ontology, subjects, True))
            example_refs = usage["Warehouse dataset"].get(subject, set())
            if example_refs:
                roots = sorted({s for s, _, _ in example_refs}, key=short)
                body += '<section class="secondary"><h2 data-i18n="exampleLinks">Examples of use</h2>'
                body += ui("instanceDisclaimer", "These are illustrative dataset statements, not additional BodyWeb axioms.", "p")
                body += '<div class="related-links">' + ", ".join(link(t, subjects, True) for t in roots[:4]) + '</div>'
                body += '<p><a href="../dataset.html" data-i18n="openDataset">Browse the SAMOD dataset</a></p>'
                body += details("exampleStatements", "Show dataset statements", relation_table(example_refs, dataset, subjects, True), "datasetUsage") + '</section>'
            if outgoing:
                body += details("rawStatements", "Raw outgoing RDF statements", relation_table(
                    [(subject, p, o) for p, o in outgoing], merged, subjects, True))
        else:
            if outgoing:
                body += '<h2 data-i18n="outgoing">Outgoing statements</h2>' + relation_table(
                    [(subject, p, o) for p, o in outgoing], merged, subjects, True)
            for source, key, heading in (("Ontology", "ontologyUsage", "Ontology connections"),
                                          ("Warehouse dataset", "datasetUsage", "Warehouse examples")):
                references = usage[source].get(subject, set())
                if references:
                    body += '<section id="' + key + '"><h2 data-i18n="' + key + '">' + heading + '</h2>'
                    body += relation_table(references, graphs[source], subjects, True) + '</section>'
            body += '<p><a href="../technical.html" data-i18n="technicalIndex">Technical RDF index</a></p>'
        (output / "resources" / (identifier(subject) + ".html")).write_text(page(title, body, True), encoding="utf-8")

    # Conceptual documentation, without dataset inventory or serialization vocabulary.
    body = '<section class="hero"><h1 data-i18n="conceptHeading">BodyWeb Ontology</h1><p data-i18n="conceptIntro">A vocabulary for representing the Web embodiment of autonomous agents, their abilities and signifiers that signal interaction possibilities.</p></section>'
    body += '<section id="ontology" class="concept-section"><h2 data-i18n="ownClasses">BodyWeb classes</h2><div class="concept-grid">'
    body += "".join(concept_card(term, ontology, subjects, True) for term in sorted(classes, key=lambda term: (term != expand("bw:Body"), short(term))))
    body += '</div><h2 data-i18n="ownProperties">BodyWeb properties</h2><div class="concept-grid">'
    body += "".join(concept_card(term, ontology, subjects, False) for term in sorted(properties, key=short))
    body += '</div></section>'

    body += '<section id="connections" class="concept-section"><h2 data-i18n="formalRelations">Formal ontology relations</h2>'
    body += ui("formalIntro", "Declared subclass, domain, range and disjointness axioms. An OWL union represents alternatives, not independent domain or range assertions.", "p")
    body += '<div class="card">' + ui("affordanceDistinction", "A signifier is a perceptible cue that signals an interaction possibility. Observable affordances concern the observable agent\'s interactions with its environment; WoT interaction affordances concern the observer\'s interactions with the body. A signifier can signal separate affordances of both kinds. BodyWeb preconditions and postconditions apply only to observable affordances.", "p") + '</div>'
    body += '<div class="card">' + ui("componentUsage", "Using body components: follow bw:hasComponent from bw:Body to bw:BodyComponent. The component may also be a sosa:Actuator, sosa:Sensor, sosa:System or td:Thing, but none is required. Keep bw:hasAbility on the body and hmas:exposesSignifier independent. To check GoodsWithinGripperReach, obtain gripper position, cargo position, common coordinate frame and maximum reach; calculate distance using the application, then validate the resulting precondition evidence with SHACL. Example positions are synthetic, not live sensor data.", "p") + '</div>'
    body += relation_table(formal, ontology, subjects) + '</section>'

    body += '<section id="external" class="concept-section"><h2 data-i18n="coreReuse">Core reused terms</h2>'
    body += ui("coreReuseIntro", "External concepts used in the BodyWeb model and its structural examples. Open a term to see the actual source relations and the original IRI.", "p")
    body += '<div class="reuse-grid">'
    for group, names in CORE_EXTERNAL.items():
        terms = [expand(name) for name in names if expand(name) in subjects]
        body += '<article class="term-card"><h3>' + escape(group) + '</h3><ul>'
        for term in terms:
            evidence = formal & usage["Ontology"].get(term, set())
            key, label = ("formalLink", "Formal relation") if evidence else ("exampleLink", "Reference or example use")
            body += '<li>' + link(term, subjects) + ' <span class="tag">' + ui(key, label) + '</span></li>'
        body += '</ul></article>'
    body += '</div>'
    body += details("complementaryTerms", "Complementary WoT affordance types",
                    '<p>' + ", ".join(link(term, subjects) for term in sorted(complementary, key=short)) + '</p>')
    body += '</section>'
    body += '<section id="dataset" class="concept-section"><h2 data-i18n="navExamples">Examples</h2><div class="card">'
    body += ui("exampleOverview", "The warehouse scenario illustrates the ontology with agents, bodies, signifiers and SHACL/QUDT constraints. It is not part of the ontology itself.", "p")
    body += '<a href="dataset.html" data-i18n="openDataset">Browse the SAMOD dataset</a></div></section>'
    body += '<section class="secondary"><p class="related-links"><a href="about.html" data-i18n="navAbout">About the ontology</a><a href="technical.html" data-i18n="technicalIndex">Technical RDF index</a></p></section>'
    (output / "index.html").write_text(page("Home", body), encoding="utf-8")

    # Dedicated SAMOD example inventory; keep original resource URLs.
    dataset_body = '<h1 data-i18n="dataset">Warehouse dataset</h1>'
    dataset_body += ui("instanceDisclaimer", "These are illustrative dataset statements, not additional BodyWeb axioms.", "p")
    dataset_body += '<div class="card"><h2 data-i18n="scenarioLinks">Scenarios and validation</h2><ul>'
    github = "https://github.com/IderliSouza/BodyWeb-Ontology/tree/main/"
    for key, label, href in (
        ("scenarioOne", "Scenario 1 — Warehouse observation", "samod/scenario-01"),
        ("scenarioTwo", "Scenario 2 — Analysing agents", "samod/scenario-02"),
        ("scenarioThree", "Scenario 3 — Requesting transport through a message", "samod/scenario-03"),
        ("experiment", "JaCaMo + Yggdrasil experiment", "experiments/jacamo-yggdrasil"),
    ):
        dataset_body += '<li><a href="' + github + href + '">' + ui(key, label) + '</a></li>'
    dataset_body += '</ul><p><a href="data/warehouse.ttl" download data-i18n="downloadDataset">Download dataset (Turtle)</a></p></div>'
    dataset_body += filter_input()
    dataset_body += named_index({s for s in dataset.subjects() if isinstance(s, URIRef)}, dataset, subjects)
    (output / "dataset.html").write_text(page("Warehouse dataset", dataset_body), encoding="utf-8")

    # Header metadata and external dependencies are kept off the conceptual landing page.
    about = '<h1 data-i18n="navAbout">About the ontology</h1>'
    about += '<p class="definition">' + literal_description(ontology, ontology_iri) + '</p>'
    about += '<p class="iri"><a href="index.html">' + escape(str(ontology_iri)) + '</a></p>'
    version = ontology.value(ontology_iri, OWL.versionInfo)
    if version:
        about += '<p>' + ui("version", "Version") + ': ' + escape(str(version)) + '</p>'
    about += '<p><a href="data/bodyweb.ttl" download data-i18n="downloadOntology">Download ontology (Turtle)</a></p>'
    for predicate, key, label, intro_key, intro in (
        (OWL.imports, "importsHeading", "Formal imports", "importsIntro", "OWL imports declare dependencies on other ontologies."),
        (URIRef(PREFIXES["dcterms"] + "references"), "referencesHeading", "References", "referencesIntro", "References identify relevant work; they do not import its axioms."),
        (RDFS.seeAlso, "seeAlsoHeading", "Complementary vocabularies", "seeAlsoIntro", "Additional resources and vocabularies; these are not OWL imports."),
    ):
        links = [link(o, subjects) for o in sorted(ontology.objects(ontology_iri, predicate), key=short)]
        if links:
            about += '<section><h2>' + ui(key, label) + '</h2>' + ui(intro_key, intro, "p") + '<ul>'
            about += "".join('<li>' + item + '</li>' for item in links) + '</ul></section>'
    about += '<p><a href="resources/' + identifier(ontology_iri) + '.html" data-i18n="rawStatements">Raw outgoing RDF statements</a></p>'
    (output / "about.html").write_text(page("About", about), encoding="utf-8")

    # Full index of RDF resources for advanced exploration; never delete source triples.
    technical = '<h1 data-i18n="technicalIndex">Technical RDF index</h1>'
    technical += ui("technicalIntro", "Complete reference index, including RDF/OWL syntax, SHACL operators, QUDT quantities and dataset-specific terms. This is not a list of BodyWeb-defined concepts.", "p")
    technical += filter_input()
    technical += named_index(subjects, merged, subjects)
    (output / "technical.html").write_text(page("Technical RDF index", technical), encoding="utf-8")
    (output / "data").mkdir(exist_ok=True)
    copyfile(SOURCES[0][1], output / "data" / "bodyweb.ttl")
    copyfile(SOURCES[1][1], output / "data" / "warehouse.ttl")
    return len(subjects), len(merged)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=ROOT / "_site")
    args = parser.parse_args()
    count, statements = build(args.output)
    print(f"Generated {count} linked resource pages from {statements} RDF statements at {args.output}")
