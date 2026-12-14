import unittest
from pathlib import Path
from rdflib import Graph, Namespace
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
