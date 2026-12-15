import re
import unittest
from pathlib import Path
from rdflib import Graph, Namespace, RDF, URIRef

ROOT = Path(__file__).resolve().parents[1] / "experiments" / "jacamo-yggdrasil"
BW = Namespace("https://w3id.org/bodyWeb/")


class ExperimentConfigurationTest(unittest.TestCase):
    def test_java_is_not_bound_to_warehouse_names_or_addresses(self):
        for path in (ROOT / "src/env").rglob("*.java"):
            with self.subTest(path=path):
                text = path.read_text(encoding="utf-8")
                self.assertNotRegex(text, r"\b(bob|charlie|david|DockA|ZoneB|box01|localhost)\b")

    def test_configured_body_addresses_match_rdf(self):
        jcm = (ROOT / "main.jcm").read_text(encoding="utf-8")
        configured = re.findall(
            r'bodyweb\.BodyArtifact\("([^"]+)",\s*"([^"]+)",\s*"([^"]+)",\s*"([^"]+)"\)', jcm
        )
        self.assertEqual(len(configured), 3)  # shipped scenario, not an infrastructure limit
        addresses = set()
        for workspace, slug, resource, publisher in configured:
            with self.subTest(slug=slug):
                address = URIRef(workspace.rstrip("/") + "/artifacts/" + slug)
                self.assertNotIn(address, addresses)
                addresses.add(address)
                graph = Graph().parse(ROOT / "src/main/resources" / resource.lstrip("/"))
                self.assertIn((address, RDF.type, BW.Body), graph)
                self.assertTrue(list(graph.subjects(BW.hasBody, address)))
                self.assertTrue(publisher)


if __name__ == "__main__":
    unittest.main()
