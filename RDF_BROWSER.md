# RDF browser (experimental branch)

This branch adds a **hyperlink-based, non-graphical** RDF browser, without editing the existing BodyWeb ontology, dataset or SAMOD files.

## Local preview

On Ubuntu/Linux:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/build_rdf_browser.py --output _site
python -m http.server 8000 --directory _site
```

Open [http://localhost:8000](http://localhost:8000) and click on a resource such as `ex:charlie`, then `bw:hasBody → ex:charlieBody`, and continue to its abilities or signifier. Ontology classes and properties have their own linked pages.

The static HTML includes outgoing and incoming RDF statements, RDF types, shortened prefixes and a resource filter. It is generated from the Turtle files. Resource links inside the site are local; links to external vocabulary resources point to the external IRI.

## GitHub Pages

A workflow at `.github/workflows/rdf-browser-pages.yml` builds and deploys this browser when files relevant to the browser change on the `feature/rdf-linked-data-browser` branch.

To make it publicly accessible, open **Settings → Pages → Build and deployment → Source → GitHub Actions** for this repository. This requires repository admin access and may trigger a workflow rerun. Check **Actions → Build and publish RDF browser**. Once successfully deployed, the expected site URL is:

https://iderlisouza.github.io/BodyWeb-Ontology/

Do **not** select a branch folder as the Pages source: this workflow requires **GitHub Actions** as the source.

GitHub Pages serves HTML representations at a separate URL from the original `w3id.org` namespace and does not change the original RDF IRIs. The builder is static and needs no SPARQL endpoint or database.

The pre-existing `main` branch is untouched.
