import unittest
from pathlib import Path
from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import OWL, RDF, RDFS, SH

ROOT = Path(__file__).resolve().parents[1]
BW = Namespace("https://iderlisouza.github.io/BodyWeb-Ontology/#")
TD = Namespace("https://www.w3.org/2019/wot/td#")
HCTL = Namespace("https://www.w3.org/2019/wot/hypermedia#")
JSONSCHEMA = Namespace("https://www.w3.org/2019/wot/json-schema#")
HMAS = Namespace("https://purl.org/hmas/")
EX = Namespace("https://example.org/warehouse/")


class BodyWebSemantics(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ontology = Graph().parse(ROOT / "ontology/bodyweb.ttl")
        cls.world = Graph().parse(ROOT / "examples/warehouse.ttl")

    def test_interaction_possibility_terminology(self):
        signifier = str(self.ontology.value(BW.signifies, RDFS.comment))
        observable = str(self.ontology.value(BW.ObservableAffordance, RDFS.comment))
        ability = str(self.ontology.value(BW.Ability, RDFS.comment))
        self.assertIn("interaction possibility that it signals", signifier)
        self.assertIn("interaction possibility of the observable agent", observable)
        self.assertIn("without the observing agent being able to invoke it directly", observable)
        self.assertIn("manifested by an agent through its body", ability)
        self.assertNotIn("behavior or effect", observable)

    def test_body_components_are_optional_and_not_equivalent_to_sosa_or_wot(self):
        SOSA = Namespace("http://www.w3.org/ns/sosa/")
        self.assertIn((BW.hasComponent, RDFS.domain, BW.Body), self.ontology)
        self.assertIn((BW.hasComponent, RDFS.range, BW.BodyComponent), self.ontology)
        self.assertFalse(list(self.ontology.objects(BW.BodyComponent, RDFS.subClassOf)))
        self.assertIn((EX.charlieBody, BW.hasComponent, EX.precisionGripper), self.world)
        self.assertIn((EX.precisionGripper, RDF.type, BW.BodyComponent), self.world)
        self.assertIn((EX.precisionGripper, RDF.type, SOSA.Actuator), self.world)
        self.assertIn((EX.cameraModule, RDF.type, TD.Thing), self.world)
        self.assertIn((EX.motorizedWheels, RDF.type, BW.BodyComponent), self.world)
        self.assertNotIn((EX.motorizedWheels, RDF.type, SOSA.System), self.world)
        self.assertFalse(list(self.world.objects(EX.precisionGripper, BW.hasAbility)))

    def test_reach_precondition_has_component_evidence_and_required_shacl_value(self):
        self.assertIn((EX.TransportFragileGoods, BW.hasPrecondition, EX.GoodsWithinGripperReach), self.world)
        self.assertEqual(self.world.value(EX.precisionGripper, EX.coordinateFrame), EX.DockA)
        self.assertEqual(self.world.value(EX.electronicComponentBoxes, EX.coordinateFrame), EX.DockA)
        self.assertEqual(float(self.world.value(EX.precisionGripper, EX.maximumReachMeters)), 1.5)
        self.assertEqual(float(self.world.value(EX.electronicComponentBoxes, EX.positionXMeters)), 0.6)
        self.assertEqual(float(self.world.value(EX.electronicComponentBoxes, EX.positionYMeters)), 0.8)
        self.assertTrue(list(self.world.objects(EX.GoodsWithinGripperReach, SH.property)))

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

    def test_observable_and_wot_affordances_are_not_confused(self):
        for affordance in (EX.TransportFragileGoods, EX.CooperativeFragileTransport):
            self.assertIn((affordance, RDF.type, BW.ObservableAffordance), self.world)
            self.assertNotIn((affordance, RDF.type, TD.InteractionAffordance), self.world)
            self.assertGreater(len(list(self.world.objects(affordance, BW.hasPrecondition))), 0)
            self.assertGreater(len(list(self.world.objects(affordance, BW.hasPostcondition))), 0)

    def test_agent_message_actions_are_distinct_and_discoverable(self):
        for agent, signifier in (
            ("bob", EX.BobCommunicationSignifier),
            ("charlie", EX.FragileTransportSignifier),
            ("david", EX.FastTransportSignifier),
        ):
            body = EX[agent + "Body"]
            action = EX["SendMessageTo" + agent.capitalize()]
            self.assertIn((EX[agent], BW.hasBody, body), self.world)
            self.assertIn((body, HMAS.exposesSignifier, signifier), self.world)
            self.assertIn((signifier, BW.signifies, action), self.world)
            self.assertIn((body, TD.hasActionAffordance, action), self.world)
            self.assertIn((action, RDF.type, TD.InteractionAffordance), self.world)
            self.assertIn((action, RDF.type, TD.ActionAffordance), self.world)
            self.assertNotIn((action, RDF.type, BW.ObservableAffordance), self.world)
            self.assertIn((action, TD.name, Literal("sendMessage")), self.world)
            self.assertIn((action, TD.hasInputSchema, EX.MessageInput), self.world)
            self.assertIn((EX.MessageInput, RDF.type, JSONSCHEMA.StringSchema), self.world)
            forms = list(self.world.objects(action, TD.hasForm))
            self.assertEqual(len(forms), 1)
            self.assertIn((forms[0], HCTL.hasOperationType, TD.invokeAction), self.world)
            self.assertIn((forms[0], HCTL.hasTarget,
                           Literal(f"https://example.org/warehouse/{agent}/messages")), self.world)
            for prop in (BW.hasPrecondition, BW.hasPostcondition):
                self.assertFalse(list(self.world.objects(action, prop)))

    def test_all_dataset_condition_subjects_are_observable(self):
        for prop in (BW.hasPrecondition, BW.hasPostcondition):
            for subject in self.world.subjects(prop, None):
                self.assertIn((subject, RDF.type, BW.ObservableAffordance), self.world)
                self.assertNotIn((subject, RDF.type, TD.InteractionAffordance), self.world)
                self.assertNotIn((subject, RDF.type, TD.ActionAffordance), self.world)

    def test_bodies_have_signifiers_and_relevant_q_udt(self):
        self.assertIn((EX.charlieBody, HMAS.exposesSignifier,
                       EX.FragileTransportSignifier), self.world)
        self.assertIn((EX.TransportUpTo20kg, RDF.type, BW.Ability), self.world)
        self.assertIn((EX.FragileTransportSignifier, BW.signifies,
                       EX.TransportFragileGoods), self.world)


if __name__ == "__main__":
    unittest.main()
