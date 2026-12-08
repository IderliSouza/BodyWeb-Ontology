import json
import unittest
from pathlib import Path
from rdflib import Graph

ROOT = Path(__file__).resolve().parents[1]

class CompetencyQuestions(unittest.TestCase):
    def test_ontology(self):
        self.assertGreater(len(Graph().parse(ROOT / "ontology/bodyweb.ttl")), 0)

    def test_queries(self):
        graph = Graph().parse(ROOT / "examples/warehouse.ttl")
        queries = sorted((ROOT / "samod").glob("*/queries/*.rq"))
        self.assertEqual(len(queries), 12)
        for query in queries:
            with self.subTest(query=query):
                expected = json.loads((query.parent.parent / "expected-results" / (query.stem + ".json")).read_text())
                actual = json.loads(graph.query(query.read_text()).serialize(format="json"))
                self.assertEqual(actual["head"]["vars"], expected["head"]["vars"])
                self.assertCountEqual(actual["results"]["bindings"], expected["results"]["bindings"])
