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

    def test_java_does_not_hardcode_domain_conditions(self):
        for path in (ROOT / "src/env").rglob("*.java"):
            with self.subTest(path=path):
                text = path.read_text(encoding="utf-8")
                self.assertNotRegex(text, r"\b(payloadCapacity|cargoMassKg|capacityKg|currentWorkspace|KiloGM|awaitingTransport|temperatureC)\b")

    def test_jason_operations_use_bodyweb_terminology(self):
        operations = {}
        for path in (ROOT / "src/env").rglob("*.java"):
            for name, parameters in re.findall(
                r"@OPERATION\s+public void (\w+)\(([^)]*)\)", path.read_text(encoding="utf-8")
            ):
                operations[name] = len(parameters.split(",")) if parameters.strip() else 0
        expected = {
            "publishBody": 1,
            "discoverBodiesInWorkspace": 3,
            "discoveredBodyAt": 3,
            "assessObservableAffordances": 10,
            "verifyProposedAffordance": 9,
            "proposeTask": 11,
            "resolveJasonRecipientForBody": 3,
        }
        self.assertEqual(operations, expected)
        for path in (ROOT / "src/agt").glob("*.asl"):
            with self.subTest(agent=path.stem):
                source = path.read_text(encoding="utf-8")
                calls = re.findall(r"^\s*(?:<-\s*)?(\w+)\(([^()]*)\)(?:\[[^]]*\])?;", source, re.M)
                # All CArtAgO calls in the shipped plans use flat arguments.
                called = {name: len(args.split(",")) for name, args in calls if name in operations}
                expected_calls = {
                    name: count for name, count in expected.items()
                    if name not in {"discoveredBodyAt", "assessObservableAffordances"}
                } if path.stem == "bob" else {"publishBody": 1}
                self.assertEqual(called, expected_calls)
                self.assertNotRegex(source, r"\b(?:publish|scanWorkspace|bodyAt|assess|agentForBody)\(")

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
