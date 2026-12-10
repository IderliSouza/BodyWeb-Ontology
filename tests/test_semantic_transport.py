import unittest

from rdflib import Literal, Namespace, URIRef
from rdflib.namespace import RDF

from scripts.check_semantic_transport import load_snapshot, verify, condition_results

EX = Namespace("https://example.org/warehouse/")
DEMO = Namespace("https://example.org/bodyweb-semantic-transport/")
QUDT = Namespace("http://qudt.org/schema/qudt/")
SAREF = Namespace("https://saref.etsi.org/core/")
HMAS = Namespace("https://purl.org/hmas/")


class SemanticTransportExperimentTests(unittest.TestCase):
    def test_before_and_after(self):
        before, after = load_snapshot("before"), load_snapshot("after")
        self.assertTrue(verify(before, "preconditions"))
        self.assertFalse(verify(before, "postconditions"))
        self.assertTrue(verify(after, "postconditions"))

    def test_condition_queries_are_linked_to_affordance_conditions(self):
        g = load_snapshot("before")
        bw = Namespace("https://w3id.org/bodyWeb/")
        for condition in g.objects(EX.RequestFragileTransport, bw.hasPrecondition):
            self.assertEqual(len(list(g.objects(condition, DEMO.askQuery))), 1)
        results = condition_results(g, "preconditions")
        self.assertIsNotNone(results)
        self.assertEqual(len(results), 4)
        self.assertTrue(all(results.values()))

    def test_capacity_is_on_bodyweb_ability_not_body(self):
        g = load_snapshot("before")
        bw = Namespace("https://w3id.org/bodyWeb/")
        self.assertIn((EX.charlieBody, bw.hasAbility, EX.TransportUpTo20kg), g)
        self.assertTrue(list(g.objects(EX.TransportUpTo20kg, DEMO.payloadCapacity)))
        self.assertFalse(list(g.objects(EX.charlieBody, DEMO.maxPayload)))

    def test_missing_ability_capacity_fails_precondition(self):
        g = load_snapshot("before")
        g.remove((EX.TransportUpTo20kg, DEMO.payloadCapacity, None))
        results = condition_results(g, "preconditions")
        self.assertFalse(results[EX.LoadWithinCarryingCapacity])

    def test_unrelated_condition_cannot_pass_by_english_label(self):
        g = load_snapshot("before")
        g.remove((EX.LoadWithinCarryingCapacity, DEMO.askQuery, None))
        self.assertFalse(verify(g, "preconditions"))

    def test_too_heavy_cargo_fails_precondition(self):
        g = load_snapshot("before")
        for weight in g.objects(DEMO.box01, DEMO.mass):
            g.set((weight, QUDT.numericValue, Literal(25)))
        self.assertFalse(verify(g, "preconditions"))

    def test_missing_gripper_actuator_type_fails_precondition(self):
        g = load_snapshot("before")
        g.remove((EX.charlieGripper, RDF.type, SAREF.Actuator))
        self.assertFalse(verify(g, "preconditions"))

    def test_missing_bodyweb_ability_fails_precondition(self):
        g = load_snapshot("before")
        bw = Namespace("https://w3id.org/bodyWeb/")
        g.remove((EX.charlieBody, bw.hasAbility, EX.GripperPressureControl))
        self.assertFalse(verify(g, "preconditions"))

    def test_missing_exposed_signifier_fails_precondition(self):
        g = load_snapshot("before")
        hmas = Namespace("https://purl.org/hmas/")
        g.remove((EX.charlieBody, hmas.exposesSignifier, EX.FragileTransportSignifier))
        self.assertFalse(verify(g, "preconditions"))

    def test_missing_signifier_affordance_link_fails_both_checks(self):
        g_before = load_snapshot("before")
        g_after = load_snapshot("after")
        bw = Namespace("https://w3id.org/bodyWeb/")
        for g in (g_before, g_after):
            g.remove((EX.FragileTransportSignifier, bw.signifies, EX.RequestFragileTransport))
        self.assertFalse(verify(g_before, "preconditions"))
        self.assertFalse(verify(g_after, "postconditions"))

    def test_missing_affordance_precondition_fails_precheck(self):
        g = load_snapshot("before")
        bw = Namespace("https://w3id.org/bodyWeb/")
        g.remove((EX.RequestFragileTransport, bw.hasPrecondition, EX.GoodsWithinGripperReach))
        self.assertFalse(verify(g, "preconditions"))

    def test_missing_affordance_postcondition_fails_postcheck(self):
        g = load_snapshot("after")
        bw = Namespace("https://w3id.org/bodyWeb/")
        g.remove((EX.RequestFragileTransport, bw.hasPostcondition, EX.GoodsRemainUndamaged))
        self.assertFalse(verify(g, "postconditions"))

    def test_missing_exposed_signifier_fails_postcheck(self):
        g = load_snapshot("after")
        g.remove((EX.charlieBody, HMAS.exposesSignifier, EX.FragileTransportSignifier))
        self.assertFalse(verify(g, "postconditions"))

    def test_missing_ability_component_link_fails_precondition(self):
        g = load_snapshot("before")
        g.remove((EX.GripperPressureControl, DEMO.realizedThroughComponent, EX.charlieGripper))
        self.assertFalse(verify(g, "preconditions"))

    def test_unavailable_route_fails_precondition(self):
        g = load_snapshot("before")
        g.set((DEMO.route01, DEMO.available, Literal(False)))
        self.assertFalse(verify(g, "preconditions"))

    def test_busy_agent_fails_precondition(self):
        g = load_snapshot("before")
        g.set((EX.charlieBody, DEMO.taskStatus, DEMO.Busy))
        self.assertFalse(verify(g, "preconditions"))

    def test_no_reach_fails_precondition(self):
        g = load_snapshot("before")
        g.remove((EX.charlieGripper, DEMO.canReachWorkspace, EX.DockA))
        self.assertFalse(verify(g, "preconditions"))

    def test_wrong_destination_fails_postcondition(self):
        g = load_snapshot("after")
        g.remove((EX.ZoneB, HMAS.contains, DEMO.box01))
        self.assertFalse(verify(g, "postconditions"))

    def test_damaged_cargo_fails_postcondition(self):
        g = load_snapshot("after")
        g.set((DEMO.box01, DEMO.condition, DEMO.Damaged))
        self.assertFalse(verify(g, "postconditions"))

    def test_source_still_contains_cargo_fails_postcondition(self):
        g = load_snapshot("after")
        g.add((EX.DockA, HMAS.contains, DEMO.box01))
        self.assertFalse(verify(g, "postconditions"))
