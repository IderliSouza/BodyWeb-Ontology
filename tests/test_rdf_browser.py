import tempfile
import unittest
from pathlib import Path

from rdflib import Graph, URIRef

from scripts.build_rdf_browser import build, identifier

ROOT = Path(__file__).resolve().parents[1]


class RDFBrowserTests(unittest.TestCase):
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
