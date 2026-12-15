# BodyWeb RDF Browser

A **hyperlink-based, non-graphical** RDF browser, generated from the ontology and warehouse dataset without changing the source Turtle files.

**Public browser:** https://iderlisouza.github.io/BodyWeb-Ontology/

## Language selector

The browser supports **English, Português and Français** in the top navigation. The choice is remembered while navigating between resource pages. Headings, navigation, help text and supported English RDF descriptive literals (labels, comments and descriptions) receive a presentation-only translation. IRIs such as `bw:Body`, RDF predicates, RDF types, the original Turtle files and the original `@en` literal language tags are unchanged. Hover over a translated literal to see its original English source text.

Translations are maintained in `scripts/rdf_browser_i18n.js` and copied into the generated site. Newly added RDF descriptions that have no translation remain in their original language until translated.

## Reused external classes and anonymous OWL structures

The browser distinguishes **BodyWeb-defined terms** from **reused external
vocabulary terms**. Every referenced named external class, property and
other IRI has a local reference page generated from the source graphs.
It links to the original canonical IRI and separately shows actual ontology
connections and warehouse example statements. It is not a copy or a new
declaration of the external ontology.

The **Connections** section lists asserted cross-vocabulary relationships:
subclasses, domains, ranges, disjointness, imports and references. The
**Reused external terms** index groups terms by vocabulary (HMAS, WoT TD,
SHACL, QUDT and others) and links to the named resources using them.

For example, opening `hmas:Agent` reveals `bw:hasBody`'s domain and
agent instances; opening `td:InteractionAffordance` reveals the OWL union
alternatives and disjointness; opening `sh:lessThanOrEquals` reveals the
capacity shape even though the constraint is inside a blank node.
QUDT terms link to named resources containing the nested quantities.
The reference tables are generated from actual RDF triples, not inferred
relationships or invented semantics.

RDF blank nodes encoding `owl:unionOf` and the RDF list structures are
not independent ontology resources. They are omitted from the top-level
resource index; an `owl:unionOf` range is displayed inline as a readable
`ObservableAffordance OR InteractionAffordance` expression on the relevant
property page. The underlying RDF is unchanged.

## Browse RDF resources

Select a resource such as `ex:charlie`, then follow `bw:hasBody` to `ex:charlieBody` and continue to its abilities or signifier. Ontology classes and properties have their own linked pages.

Each page displays outgoing RDF statements, incoming RDF references, RDF types and shortened IRIs. The index includes a resource filter. Every referenced term links to its corresponding HTML page, including external predicates, types, and nested SHACL terms. External reference pages also retain a canonical-IRI link. Some external IRIs might not have human-readable pages.

## Local preview

On Ubuntu/Linux, from the repository root:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/build_rdf_browser.py --output _site
python -m http.server 8000 --directory _site
```

Open http://localhost:8000.

## Publishing with GitHub Pages

The workflow `.github/workflows/rdf-browser-pages.yml` generates and publishes the browser automatically from the `main` branch when the ontology, dataset, generator or workflow changes.

The repository uses **Settings → Pages → Build and deployment → Source: GitHub Actions**. The resulting site is hosted at:

https://iderlisouza.github.io/BodyWeb-Ontology/

GitHub Pages serves HTML representations at a separate URL from the original `w3id.org` namespace and does not change the original RDF IRIs. No SPARQL endpoint or database is required.
