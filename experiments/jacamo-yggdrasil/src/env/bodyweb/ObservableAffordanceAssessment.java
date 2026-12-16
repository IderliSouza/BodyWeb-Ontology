package bodyweb;

import java.util.List;
import java.util.function.Predicate;
import org.apache.jena.rdf.model.*;
import org.apache.jena.vocabulary.RDF;
import static bodyweb.BodyWebClientArtifact.*;

/** Discovers conditions from the BodyWeb graph; the caller supplies the task bindings. */
final class ObservableAffordanceAssessment {
    record Result(boolean recommendedContextMatches, boolean preconditionsSatisfied,
                  boolean destinationPostconditionPatternMatchesGoal) {
        boolean matches() {
            return recommendedContextMatches && preconditionsSatisfied
                    && destinationPostconditionPatternMatchesGoal;
        }
        int score() {
            return (recommendedContextMatches ? 1 : 0) + (preconditionsSatisfied ? 1 : 0)
                    + (destinationPostconditionPatternMatchesGoal ? 1 : 0);
        }
    }

    /**
     * The role predicates are supplied by the observing agent, not inferred from arbitrary
     * shapes. The assessment node is local and is never published in an agent's body.
     */
    static Result evaluate(Model bodyGraph, Model thingGraph, String bodyUri, String thingUri,
                           String destinationUri, String bodyRole, String thingRole,
                           String destinationRole, String goalPath) {
        Model data = ModelFactory.createDefaultModel().add(bodyGraph).add(thingGraph);
        Resource body = data.createResource(bodyUri);
        Resource thing = data.createResource(thingUri);
        Resource focus = data.createResource("urn:bodyweb:assessment:" + java.util.UUID.randomUUID());
        data.add(focus, p(bodyRole), body);
        data.add(focus, p(thingRole), thing);
        data.add(focus, p(destinationRole), data.createResource(destinationUri));
        return evaluate(bodyGraph, data, body, thing, focus,
                condition -> GoalPatternAssessment.matches(bodyGraph, condition, goalPath, destinationRole));
    }

    /** Generic observation; the goal policy is supplied separately and can be replaced. */
    static Result evaluate(Model bodyGraph, Model data, Resource body, Resource thing,
                           Resource focus, Predicate<Resource> matchesGoal) {
        Result best = new Result(false, false, false);
        for (Resource signifier : linkedResources(bodyGraph, body, HMAS + "exposesSignifier")) {
            boolean contextMatches = allConditionsConform(bodyGraph, data, thing,
                    linkedResources(bodyGraph, signifier, BW + "recommendsContext"));
            for (Resource affordance : linkedResources(bodyGraph, signifier, BW + "signifies")) {
                if (!bodyGraph.contains(affordance, RDF.type,
                        bodyGraph.createResource(BW + "ObservableAffordance"))) continue;
                List<Resource> preconditions = linkedResources(bodyGraph, affordance, BW + "hasPrecondition");
                boolean preconditionsSatisfied = allConditionsConform(bodyGraph, data, focus, preconditions);
                boolean goalMatches = linkedResources(bodyGraph, affordance, BW + "hasPostcondition")
                        .stream().anyMatch(matchesGoal);
                // Keep all evidence tied to the same signifier and observable affordance.
                Result current = new Result(contextMatches, preconditionsSatisfied, goalMatches);
                if (current.matches()) return current;
                if (current.score() > best.score()) best = current;
            }
        }
        return best;
    }

    private static boolean allConditionsConform(Model shapes, Model data, Resource focus,
                                                 List<Resource> conditions) {
        // No declared condition is not positive evidence of suitability in this experiment.
        return !conditions.isEmpty() && conditions.stream()
                .allMatch(condition -> conformsToShape(data, shapes, condition, focus));
    }

    private static List<Resource> linkedResources(Model graph, Resource subject, String predicate) {
        return graph.listObjectsOfProperty(subject, p(predicate)).toList().stream()
                .map(node -> {
                    if (!node.isResource()) throw new IllegalStateException("Expected RDF resource: " + predicate);
                    return node.asResource();
                }).toList();
    }
}
