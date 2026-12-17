package bodyweb;

import java.math.BigDecimal;
import org.apache.jena.rdf.model.*;
import org.apache.jena.vocabulary.RDF;
import static bodyweb.BodyWebClientArtifact.*;

/**
 * Assessment of observable affordances signaled by an observable agent's body
 * for this mass-constrained transport task.
 * Domain property names belong to this policy, while their namespace and all
 * resource identities are supplied by the caller. Not a generic goal reasoner.
 */
final class TransportAssessment {
    private static final String QUDT = "http://qudt.org/schema/qudt/";

    record Result(boolean recommendedContextMatches, boolean capacityPreconditionSatisfied,
                  boolean destinationPostconditionPatternMatchesGoal, boolean routePreconditionSatisfied) {
        boolean matches() {
            return recommendedContextMatches && capacityPreconditionSatisfied
                    && destinationPostconditionPatternMatchesGoal && routePreconditionSatisfied;
        }
        int score() {
            return (recommendedContextMatches ? 1 : 0)
                    + (capacityPreconditionSatisfied ? 1 : 0)
                    + (destinationPostconditionPatternMatchesGoal ? 1 : 0)
                    + (routePreconditionSatisfied ? 1 : 0);
        }
    }

    static Result evaluateObservableAffordances(Model bodyGraph, Model cargoGraph, Model sourceWorkspaceGraph,
                           String bodyUri, String cargoUri, String destinationUri, String vocabulary) {
        Model data = ModelFactory.createDefaultModel().add(bodyGraph).add(cargoGraph);
        Resource body = data.createResource(bodyUri);
        Resource cargo = data.createResource(cargoUri);
        Resource destination = data.createResource(destinationUri);
        Result best = new Result(false, false, false, false);

        StmtIterator signifiers = bodyGraph.listStatements(body, p(HMAS + "exposesSignifier"), (RDFNode) null);
        while (signifiers.hasNext()) {
            RDFNode node = signifiers.nextStatement().getObject();
            if (!node.isResource()) continue;
            Resource signifier = node.asResource();
            Statement recommendedContext = bodyGraph.getProperty(signifier, p(BW + "recommendsContext"));
            boolean recommendedContextMatches = recommendedContext != null && recommendedContext.getObject().isResource()
                    && conformsToShape(data, bodyGraph, recommendedContext.getResource(), cargo);
            StmtIterator signaledAffordances = bodyGraph.listStatements(signifier, p(BW + "signifies"), (RDFNode) null);
            while (signaledAffordances.hasNext()) {
                RDFNode signaledAffordanceNode = signaledAffordances.nextStatement().getObject();
                if (!signaledAffordanceNode.isResource()) continue;
                Resource observableAffordance = signaledAffordanceNode.asResource();
                if (!bodyGraph.contains(observableAffordance, RDF.type, bodyGraph.createResource(BW + "ObservableAffordance"))) {
                    continue;
                }
                // Recognize a postcondition pattern, not an actual or guaranteed outcome.
                boolean destinationPostconditionPatternMatchesGoal =
                        matchesDestinationPostconditionPattern(bodyGraph, observableAffordance, vocabulary);
                boolean capacityPreconditionSatisfied = satisfiesCapacityPrecondition(
                        bodyGraph, cargoGraph, data, body, cargo, destination, observableAffordance, vocabulary);
                // Keep the recommended context and conditions of one signaled observable affordance together.
                boolean routePreconditionSatisfied = satisfiesRoutePrecondition(
                        bodyGraph, sourceWorkspaceGraph, body, destination, observableAffordance, vocabulary);
                Result current = new Result(recommendedContextMatches, capacityPreconditionSatisfied,
                        destinationPostconditionPatternMatchesGoal, routePreconditionSatisfied);
                if (current.matches()) return current;
                if (current.score() > best.score()) best = current;
            }
        }
        return best;
    }

    private static boolean matchesDestinationPostconditionPattern(Model graph, Resource observableAffordance, String vocabulary) {
        StmtIterator postconditions = graph.listStatements(observableAffordance, p(BW + "hasPostcondition"), (RDFNode) null);
        while (postconditions.hasNext()) {
            RDFNode postconditionNode = postconditions.nextStatement().getObject();
            if (!postconditionNode.isResource()) continue;
            StmtIterator rules = graph.listStatements(postconditionNode.asResource(), p(SH + "property"), (RDFNode) null);
            while (rules.hasNext()) {
                RDFNode rule = rules.nextStatement().getObject();
                if (rule.isResource() && graph.contains(rule.asResource(), p(SH + "path"),
                        graph.createResource(vocabulary + "currentWorkspace")) &&
                        graph.contains(rule.asResource(), p(SH + "equals"),
                        graph.createResource(vocabulary + "destination"))) return true;
            }
        }
        return false;
    }

    private static boolean satisfiesCapacityPrecondition(Model graph, Model cargoGraph, Model data,
            Resource body, Resource cargo, Resource destination, Resource observableAffordance, String vocabulary) {
        if (!cargoGraph.contains(cargo, p(vocabulary + "mass"))) return false;
        BigDecimal weight = kg(cargoGraph, cargo, p(vocabulary + "mass"));
        StmtIterator abilities = graph.listStatements(body, p(BW + "hasAbility"), (RDFNode) null);
        while (abilities.hasNext()) {
            RDFNode ability = abilities.nextStatement().getObject();
            if (!ability.isResource() || !graph.contains(ability.asResource(), p(vocabulary + "payloadCapacity"))) continue;
            BigDecimal max = kg(graph, ability.asResource(), p(vocabulary + "payloadCapacity"));
            Model assessment = ModelFactory.createDefaultModel().add(data);
            Resource focus = assessment.createResource("urn:bodyweb:assessment:" + java.util.UUID.randomUUID());
            assessment.add(focus, p(vocabulary + "executor"), body);
            assessment.add(focus, p(vocabulary + "cargo"), cargo);
            assessment.add(focus, p(vocabulary + "destination"), destination);
            assessment.add(focus, p(vocabulary + "capacityKg"), assessment.createTypedLiteral(max));
            assessment.add(focus, p(vocabulary + "cargoMassKg"), assessment.createTypedLiteral(weight));
            StmtIterator preconditions = graph.listStatements(observableAffordance, p(BW + "hasPrecondition"), (RDFNode) null);
            while (preconditions.hasNext()) {
                RDFNode preconditionNode = preconditions.nextStatement().getObject();
                if (!preconditionNode.isResource()) continue;
                // Capacity is evaluated here; the route shape is evaluated separately.
                // Gripper reach remains unknown until geometric data is available.
                StmtIterator rules = graph.listStatements(preconditionNode.asResource(), p(SH + "property"), (RDFNode) null);
                while (rules.hasNext()) {
                    RDFNode rule = rules.nextStatement().getObject();
                    if (rule.isResource() && graph.contains(rule.asResource(), p(SH + "path"),
                            graph.createResource(vocabulary + "cargoMassKg")) &&
                            graph.contains(rule.asResource(), p(SH + "lessThanOrEquals"),
                            graph.createResource(vocabulary + "capacityKg")) &&
                            conformsToShape(assessment, graph, preconditionNode.asResource(), focus)) return true;
                }
            }
        }
        return false;
    }

    /**
     * Workspace containment alone is not a route. Evaluate the route shape
     * only against an explicit directed source-to-destination RDF link.
     */
    private static boolean satisfiesRoutePrecondition(Model graph, Model workspaceGraph,
            Resource body, Resource destination, Resource observableAffordance, String vocabulary) {
        Statement location = graph.getProperty(body, p(BW + "hasLocation"));
        if (location == null || !location.getObject().isURIResource()) return false;
        Resource source = location.getResource();
        if (!workspaceGraph.contains(source, p(vocabulary + "routeAvailableTo"), destination)) return false;
        StmtIterator preconditions = graph.listStatements(observableAffordance, p(BW + "hasPrecondition"), (RDFNode) null);
        while (preconditions.hasNext()) {
            RDFNode candidate = preconditions.nextStatement().getObject();
            if (!candidate.isResource()) continue;
            Resource shape = candidate.asResource();
            StmtIterator rules = graph.listStatements(shape, p(SH + "property"), (RDFNode) null);
            while (rules.hasNext()) {
                RDFNode rule = rules.nextStatement().getObject();
                if (rule.isResource() && graph.contains(rule.asResource(), p(SH + "path"),
                        graph.createResource(vocabulary + "routeAvailable"))) {
                    Model assessment = ModelFactory.createDefaultModel().add(workspaceGraph);
                    Resource focus = assessment.createResource("urn:bodyweb:route-assessment:" + java.util.UUID.randomUUID());
                    assessment.add(focus, p(vocabulary + "routeAvailable"), assessment.createTypedLiteral(true));
                    return conformsToShape(assessment, graph, shape, focus);
                }
            }
        }
        // No route precondition (or no route evidence) means not verified.
        return false;
    }

    private static BigDecimal kg(Model m, Resource subject, Property quantityProperty) {
        Resource quantity = requiredResource(m, subject, quantityProperty);
        Resource kilogram = m.createResource("http://qudt.org/vocab/unit/KiloGM");
        if (!m.contains(quantity, p(QUDT + "unit"), kilogram)) {
            throw new IllegalStateException("Expected QUDT kilograms for " + quantityProperty);
        }
        Statement v = m.getProperty(quantity, p(QUDT + "numericValue"));
        if (v == null || !v.getObject().isLiteral()) {
            throw new IllegalStateException("Missing quantity value for " + subject);
        }
        return new BigDecimal(v.getLiteral().getLexicalForm());
    }
}
