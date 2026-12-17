# BodyWeb RDF Browser

A **hyperlink-based, non-graphical** RDF browser, generated from the ontology and warehouse dataset without changing the source Turtle files.

**Public browser:** https://iderlisouza.github.io/BodyWeb-Ontology/

## Stable BodyWeb term pages and w3id.org redirects

The RDF Browser generates readable pages for BodyWeb terms, for example:

- `bw:Body`: https://iderlisouza.github.io/BodyWeb-Ontology/resources/bw-Body.html
- `bw:Ability`: https://iderlisouza.github.io/BodyWeb-Ontology/resources/bw-Ability.html
- `bw:ObservableAffordance`: https://iderlisouza.github.io/BodyWeb-Ontology/resources/bw-ObservableAffordance.html

These are documentation URLs, **not replacements for the canonical RDF IRIs**.
The authoritative identifiers remain `https://w3id.org/bodyWeb/Body` and so on.
The ontology namespace and all published example RDF retain those identifiers.

The proposed w3id.org Apache redirects are prepared at
[`w3id/ids/bodyWeb/.htaccess`](w3id/ids/bodyWeb/.htaccess).
**They are not activated by committing to this repository.**
To make canonical IRIs dereferenceable, contribute that exact file at
`ids/bodyWeb/.htaccess` in the external
[`perma-id/w3id.org` repository](https://github.com/perma-id/w3id.org)
and have the pull request accepted. Once deployed, a visit to
`https://w3id.org/bodyWeb/Body` redirects to the matching RDF Browser
page. This is a human-readable HTML redirect; RDF clients needing Turtle
content negotiation require an additional rule or hosting arrangement.


## Language selector

The browser supports **English, Português and Français** in the top navigation. The choice is remembered while navigating between resource pages. Headings, navigation, help text and supported English RDF descriptive literals (labels, comments and descriptions) receive a presentation-only translation. IRIs such as `bw:Body`, RDF predicates, RDF types, the original Turtle files and the original `@en` literal language tags are unchanged. Hover over a translated literal to see its original English source text.

Translations are maintained in `scripts/rdf_browser_i18n.js` and copied into the generated site. Newly added RDF descriptions that have no translation remain in their original language until translated.

## Conceptual documentation and technical exploration

The home page prioritizes the **BodyWeb-defined classes and object properties**,
including their definitions, superclass, domain and range relations. The
`bw:BodyComponent` and `bw:hasComponent` pages link to the warehouse examples. It presents
formal subclass, domain, range and disjointness axioms separately from external
reference annotations and example statements.

The overview includes a translated, practical guide to body components:
follow `bw:hasComponent` from a body, add optional SOSA/WoT types only where
appropriate, keep abilities and signifiers independent, and obtain geometry
from component and cargo RDF to assess `GoodsWithinGripperReach`. The
sample coordinates are simulated, not live sensor measurements.

The overview explains that a signifier is a perceptible cue that signals an
interaction possibility. It distinguishes the observable agent's interaction
possibilities with its environment (`bw:ObservableAffordance`) from the
observer's interaction possibilities with the body (`td:InteractionAffordance`).
Only observable affordances have BodyWeb preconditions and postconditions. The dataset view links to Scenario 3 and the
three message actions, including Charlie’s signified action. Its WoT forms
are illustrative interface descriptions, not deployed request endpoints.

The following views have different purposes:

| View | Purpose |
| --- | --- |
| [Ontology overview](https://iderlisouza.github.io/BodyWeb-Ontology/) | BodyWeb concepts, formal relations, core reused HMAS/WoT/SHACL terms |
| [Examples](https://iderlisouza.github.io/BodyWeb-Ontology/dataset.html) | SAMOD warehouse instances, constraints, scenario documentation and the Docker experiment |
| [About](https://iderlisouza.github.io/BodyWeb-Ontology/about.html) | Ontology IRI, version, formal imports, references, complementary vocabularies and Turtle download |
| [Technical RDF index](https://iderlisouza.github.io/BodyWeb-Ontology/technical.html) | Complete reference index, including RDF/OWL syntax, SHACL operators, QUDT quantities and domain-specific terms |

Each concept page highlights actual formal axioms, then links to relevant
illustrative instances. Raw statements and example triples are available in
expandable sections, not shown as equivalent ontology axioms. The Body page
also distinguishes the example uses of `hmas:contains` and
`hmas:exposesSignifier` from formal ontology relations.

External terms retain internal reference pages with links to their canonical
IRIs and the actual source statements. These pages do not declare or copy the
external ontology. OWL unions and nested SHACL expressions remain inline;
blank nodes are not indexed as standalone resources.

The generated site preserves all existing named resource URLs and publishes
unchanged copies of the original Turtle files for download. The reorganization
does not add, remove or infer RDF triples.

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
