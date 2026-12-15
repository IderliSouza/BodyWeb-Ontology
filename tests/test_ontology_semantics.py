import unittest
from pathlib import Path
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import OWL, RDF, RDFS, SH

ROOT = Path(__file__).resolve().parents[1]
BW = Namespace("https://w3id.org/bodyWeb/")
TD = Namespace("https://www.w3.org/2019/wot/td#")
HMAS = Namespace("https://purl.org/hmas/")
EX = Namespace("https://example.org/warehouse/")


class BodyWebSemantics(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ontology = Graph().parse(ROOT / "ontology/bodyweb.ttl")
        cls.world = Graph().parse(ROOT / "examples/warehouse.ttl")

    def test_disjoint_affordance_kinds(self):
        self.assertIn((BW.ObservableAffordance, OWL.disjointWith,
                       TD.InteractionAffordance), self.ontology)
        self.assertNotIn((BW.signifies, RDFS.range,
                          TD.InteractionAffordance), self.ontology)

    def test_external_ontology_reuse_is_explicit(self):
        imports = set(self.ontology.objects(URIRef(str(BW)), OWL.imports))
        self.assertIn(Namespace("https://purl.org/hmas/")["core"], imports)
        self.assertIn(Namespace("https://www.w3.org/2019/wot/")["td"], imports)
        self.assertIn((BW.Body, RDFS.subClassOf, TD.Thing), self.ontology)
        self.assertIn((BW.Body, RDFS.subClassOf, HMAS.Artifact), self.ontology)
        self.assertIn((BW.Body, RDFS.subClassOf, HMAS.ResourceProfile), self.ontology)

    def test_signifier_range_preserves_both_affordance_alternatives(self):
        self.assertEqual(set(self.ontology.objects(BW.signifies, RDFS.domain)),
                         {HMAS.Signifier})
        alternatives = list(self.ontology.objects(BW.signifies, RDFS.range))
        self.assertEqual(len(alternatives), 1)
        union_nodes = list(self.ontology.objects(alternatives[0], OWL.unionOf))
        self.assertEqual(len(union_nodes), 1)
        members = set(self.ontology.items(union_nodes[0]))
        self.assertEqual(members, {BW.ObservableAffordance, TD.InteractionAffordance})
        self.assertNotIn((BW.signifies, RDF.type, OWL.FunctionalProperty), self.ontology)

    def test_conditions_apply_only_to_observable_affordances(self):
        for prop, condition in ((BW.hasPrecondition, BW.Precondition),
                                (BW.hasPostcondition, BW.Postcondition)):
            self.assertEqual(set(self.ontology.objects(prop, RDFS.domain)),
                             {BW.ObservableAffordance})
            self.assertEqual(set(self.ontology.objects(prop, RDFS.range)), {condition})

    def test_context_pre_and_post_are_shacl_shapes(self):
        for kind in (BW.RecommendedContext, BW.Precondition, BW.Postcondition):
            self.assertIn((kind, RDFS.subClassOf, SH.NodeShape), self.ontology)
        for instance in (EX.FragileGoodsAwaitingTransport,
                         EX.LoadWithinCarryingCapacity,
                         EX.GoodsTransferredBetweenWorkspaces):
            self.assertIn((instance, RDF.type, SH.NodeShape), self.world)

    def test_behavior_vs_td_are_not_confused(self):
        for behavior in (EX.TransportFragileGoods, EX.CooperativeFragileTransport):
            self.assertIn((behavior, RDF.type, BW.ObservableAffordance), self.world)
            self.assertNotIn((behavior, RDF.type, TD.InteractionAffordance), self.world)
            self.assertGreater(len(list(self.world.objects(behavior, BW.hasPrecondition))), 0)
            self.assertGreater(len(list(self.world.objects(behavior, BW.hasPostcondition))), 0)

    def test_bodies_have_signifiers_and_relevant_q_udt(self):
        self.assertIn((EX.charlieBody, HMAS.exposesSignifier,
                       EX.FragileTransportSignifier), self.world)
        self.assertIn((EX.TransportUpTo20kg, RDF.type, BW.Ability), self.world)
        self.assertIn((EX.FragileTransportSignifier, BW.signifies,
                       EX.TransportFragileGoods), self.world)


if __name__ == "__main__":
    unittest.main()
