import json
import tempfile
import unittest
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit

from rdflib import Graph, URIRef
from rdflib.namespace import RDFS

from scripts.build_rdf_browser import build, identifier

ROOT = Path(__file__).resolve().parents[1]


class RDFBrowserTests(unittest.TestCase):
    def test_ontology_comments_have_current_browser_translations(self):
        ontology = Graph().parse(ROOT / "ontology/bodyweb.ttl")
        translations = (ROOT / "scripts/rdf_browser_i18n.js").read_text(encoding="utf-8")
        for comment in ontology.objects(None, RDFS.comment):
            if comment.language == "en":
                self.assertIn(json.dumps(str(comment), ensure_ascii=False) + ":", translations)
        self.assertIn("sem que o agente observador possa acioná-la diretamente", translations)
        self.assertIn("sans que l’agent observateur puisse l’invoquer directement", translations)

    def test_external_affordance_and_no_blank_node_index_rows(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            build(path)
            index = (path / "index.html").read_text(encoding="utf-8")
            self.assertIn('id="external"', index)
            self.assertIn("td:InteractionAffordance", index)
            self.assertIn("td:ActionAffordance", index)
            self.assertIn("HMAS", index)
            self.assertNotIn("<code>_:", index)
            ontology = (path / "resources" / (identifier(
                URIRef("https://iderlisouza.github.io/BodyWeb-Ontology/#signifies")) + ".html"))
            self.assertTrue(ontology.exists())
            content = ontology.read_text(encoding="utf-8")
            self.assertIn("td:InteractionAffordance", content)
            self.assertIn("bw:ObservableAffordance", content)
            self.assertIn("OR", content)

    def test_build_and_internal_links(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            count, triples = build(path)
            self.assertGreater(count, 20)
            self.assertGreater(triples, 50)
            self.assertTrue((path / "index.html").exists())
            self.assertTrue((path / "assets/style.css").exists())
            translations = (path / "assets/i18n.js").read_text(encoding="utf-8")
            for language in ("en:", "pt:", "fr:"):
                self.assertIn(language, translations)
            index = (path / "index.html").read_text(encoding="utf-8")
            self.assertIn('id="rdf-language"', index)
            self.assertIn("assets/i18n.js", index)
            charlie = URIRef("https://example.org/warehouse/charlie")
            body = URIRef("https://example.org/warehouse/charlieBody")
            charlie_file = path / "resources" / (identifier(charlie) + ".html")
            self.assertTrue(charlie_file.exists())
            content = charlie_file.read_text(encoding="utf-8")
            self.assertIn(identifier(body) + ".html", content)
            self.assertIn("bw:hasBody", content)
            self.assertNotIn("vis-network", content)

    def test_external_terms_have_bidirectional_links_and_source_evidence(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            before = Graph().parse(ROOT / "ontology/bodyweb.ttl", format="turtle")
            build(path)

            def resource(iri):
                return (path / "resources" / (identifier(URIRef(iri)) + ".html")).read_text(encoding="utf-8")

            bw = "https://iderlisouza.github.io/BodyWeb-Ontology/#"
            hmas = "https://purl.org/hmas/"
            td = "https://www.w3.org/2019/wot/td#"
            sh = "http://www.w3.org/ns/shacl#"
            ex = "https://example.org/warehouse/"
            qudt = "http://qudt.org/schema/qudt/"
            for external, expected in (
                (hmas + "Agent", ("bw:hasBody", "rdfs:domain", "ex:charlie")),
                (hmas + "exposesSignifier", ("ex:charlieBody", "ex:FragileTransportSignifier")),
                (td + "InteractionAffordance", ("bw:signifies", "bw:ObservableAffordance", "OR", "ex:SendMessageToCharlie")),
                (sh + "NodeShape", ("bw:RecommendedContext", "bw:Precondition", "bw:Postcondition")),
                (sh + "lessThanOrEquals", ("ex:LoadWithinCarryingCapacity", "ex:capacityKg")),
                (qudt + "numericValue", ("ex:TransportUpTo20kg", "20.0")),
            ):
                html = resource(external)
                self.assertIn('href="' + external + '"', html)
                if external != qudt + "numericValue":
                    self.assertIn('id="ontologyUsage"', html)
                self.assertIn('id="datasetUsage"', html)
                for term in expected:
                    self.assertIn(term, html)
                if external == td + "InteractionAffordance":
                    self.assertNotIn("bw:hasPrecondition", html)
                    self.assertNotIn("bw:hasPostcondition", html)
                self.assertNotIn("<code>_:", html)

            # Axiom and instance pages lead to the same external-term page.
            self.assertIn(identifier(URIRef(td + "Thing")) + ".html", resource(bw + "Body"))
            self.assertIn(identifier(URIRef(hmas + "exposesSignifier")) + ".html", resource(ex + "charlieBody"))
            self.assertIn(identifier(URIRef(sh + "lessThanOrEquals")) + ".html", resource(ex + "LoadWithinCarryingCapacity"))
            index = (path / "index.html").read_text(encoding="utf-8")
            self.assertIn('id="connections"', index)
            self.assertIn('data-i18n="affordanceDistinction"', index)
            self.assertIn('data-i18n="componentUsage"', index)
            self.assertIn("bw:hasComponent", index)
            self.assertIn('resources/' + identifier(URIRef(hmas + "Agent")) + ".html", index)
            after = Graph().parse(ROOT / "ontology/bodyweb.ttl", format="turtle")
            self.assertTrue(before.isomorphic(after))

    def test_every_generated_internal_link_resolves(self):
        class Links(HTMLParser):
            def __init__(self):
                super().__init__()
                self.urls = []

            def handle_starttag(self, tag, attrs):
                self.urls.extend(value for key, value in attrs if key in ("href", "src") and value)

        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            build(path)
            for page in path.rglob("*.html"):
                parser = Links()
                parser.feed(page.read_text(encoding="utf-8"))
                for url in parser.urls:
                    target = urlsplit(url)
                    if not target.scheme and not target.netloc and target.path:
                        self.assertTrue((page.parent / target.path).is_file(), (page, url))

    def test_conceptual_home_excludes_technical_and_dataset_inventory(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            count, triples = build(path)
            home = (path / "index.html").read_text(encoding="utf-8")
            dataset = (path / "dataset.html").read_text(encoding="utf-8")
            technical = (path / "technical.html").read_text(encoding="utf-8")
            about = (path / "about.html").read_text(encoding="utf-8")
            self.assertIn('data-i18n="ownClasses"', home)
            self.assertIn('data-i18n="ownProperties"', home)
            self.assertEqual(home.count('class="term-card" id="'), 15)
            first_card = home.split('class="term-card" id="Body"><h3><a', 1)[1].split("</h3>", 1)[0]
            self.assertIn("bw:Body", first_card)
            for term in ("rdf:first", "owl:imports", "qudt:numericValue", "sh:minCount",
                         "ex:charlie", "ex:payloadCapacity"):
                self.assertNotIn(term, home)
                self.assertIn(term, technical)
            for term in ("bw:Body", "bw:hasAbility", "hmas:Agent", "hmas:contains",
                         "hmas:exposesSignifier", "td:InteractionAffordance", "sh:NodeShape"):
                self.assertIn(term, home)
            self.assertIn("ex:charlie", dataset)
            self.assertIn("ex:SendMessageToCharlie", dataset)
            self.assertIn("ex:precisionGripper", dataset)
            self.assertIn("sosa:Actuator", dataset)
            self.assertIn("samod/scenario-03", dataset)
            self.assertNotIn("ex:SendMessageToCharlie", home)
            self.assertNotIn("ex:charlie", about)
            self.assertIn('data-i18n="importsHeading"', about)
            self.assertIn('data-i18n="referencesHeading"', about)
            self.assertIn('data-i18n="seeAlsoHeading"', about)
            self.assertEqual((path / "data/bodyweb.ttl").read_bytes(),
                             (ROOT / "ontology/bodyweb.ttl").read_bytes())
            self.assertEqual((path / "data/warehouse.ttl").read_bytes(),
                             (ROOT / "examples/warehouse.ttl").read_bytes())
            self.assertEqual(len(list((path / "resources").glob("*.html"))), count)
            body = (path / "resources" / (identifier(
                URIRef("https://iderlisouza.github.io/BodyWeb-Ontology/#Body")) + ".html")).read_text(encoding="utf-8")
            self.assertIn('data-i18n="formalRelations"', body)
            self.assertIn('data-i18n="structuralExamples"', body)
            self.assertIn('<details id="datasetUsage">', body)
