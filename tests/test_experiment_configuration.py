import re
import unittest
from pathlib import Path
from rdflib import Graph, Namespace, RDF, URIRef

ROOT = Path(__file__).resolve().parents[1] / "experiments" / "jacamo-yggdrasil"
BW = Namespace("https://iderlisouza.github.io/BodyWeb-Ontology/#")


class ExperimentConfigurationTest(unittest.TestCase):
    def test_java_is_not_bound_to_warehouse_names_or_addresses(self):
        for path in (ROOT / "src/env").rglob("*.java"):
            with self.subTest(path=path):
                text = path.read_text(encoding="utf-8")
                self.assertNotRegex(text, r"\b(bob|charlie|david|DockA|ZoneB|box01|localhost)\b")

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
            "assessObservableTransportAffordances": 8,
            "resolveJasonRecipientForBody": 3,
        }
        self.assertEqual(operations, expected)
        for path in (ROOT / "src/agt").glob("*.asl"):
            with self.subTest(agent=path.stem):
                source = path.read_text(encoding="utf-8")
                calls = re.findall(r"^\s*(?:<-\s*)?(\w+)\(([^()]*)\)(?:\[[^]]*\])?;", source, re.M)
                # All CArtAgO calls in the shipped plans use flat arguments.
                called = {name: len(args.split(",")) for name, args in calls if name in operations}
                expected_calls = expected if path.stem == "bob" else {"publishBody": 1}
                self.assertEqual(called, expected_calls)
                self.assertNotRegex(source, r"\b(?:publish|scanWorkspace|bodyAt|assess|agentForBody)\(")

    def test_all_bodyweb_terms_are_declared_in_ontology(self):
        """No experiment may invent a bw: predicate or class outside the ontology."""
        from rdflib.namespace import OWL

        ontology = Graph().parse(ROOT.parents[1] / "ontology/bodyweb.ttl")
        declared = set(ontology.subjects(RDF.type, OWL.Class))
        declared.update(ontology.subjects(RDF.type, OWL.ObjectProperty))
        declared.update(ontology.subjects(RDF.type, OWL.DatatypeProperty))

        ttl_files = [ROOT.parents[1] / "examples/warehouse.ttl"]
        ttl_files.extend(ROOT.rglob("*.ttl"))
        for path in ttl_files:
            with self.subTest(path=path):
                data = Graph().parse(path, format="turtle")
                used = set()
                for subject, predicate, obj in data:
                    used.update(x for x in (subject, predicate, obj)
                                if isinstance(x, URIRef) and str(x).startswith(str(BW)))
                self.assertFalse(used - declared,
                                 f"Undeclared BodyWeb IRIs: {used - declared}")

    def test_workspace_owns_containment_not_body_location(self):
        HMAS = Namespace("https://purl.org/hmas/")
        dock = URIRef("http://localhost:8080/workspaces/DockA")
        description = Graph().parse(ROOT / "yggdrasil/data/dock.ttl")
        self.assertIn((dock, RDF.type, HMAS.Workspace), description)
        self.assertTrue(list(description.objects(dock, HMAS.contains)))
        for name in ("bob", "charlie", "david"):
            body = URIRef(f"{dock}/artifacts/{name}Body")
            body_description = Graph().parse(
                ROOT / f"src/main/resources/bodies/{name}.ttl")
            self.assertIn((body, RDF.type, BW.Body), body_description)
            self.assertFalse(any(str(p).endswith("hasLocation")
                                 for p in body_description.predicates(body, None)))
        java = (ROOT / "src/env/bodyweb/BodyWebClientArtifact.java").read_text()
        self.assertIn('HMAS + "contains"', java)
        self.assertNotIn('BW + "hasLocation"', java)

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
