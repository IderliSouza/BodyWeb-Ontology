import tempfile
import unittest
from pathlib import Path

from rdflib import Graph, URIRef

from scripts.build_rdf_browser import build, identifier

ROOT = Path(__file__).resolve().parents[1]


class RDFBrowserTests(unittest.TestCase):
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
                URIRef("https://w3id.org/bodyWeb/signifies")) + ".html"))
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
