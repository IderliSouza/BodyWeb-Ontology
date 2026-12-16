package bodyweb;

import org.apache.jena.rdf.model.*;
import static bodyweb.BodyWebClientArtifact.*;

/**
 * Recognizes the configured SHACL property-equality pattern for the observer's goal.
 * This is not a general goal reasoner and does not establish a future outcome.
 */
final class GoalPatternAssessment {
    static boolean matches(Model graph, Resource postcondition, String pathUri, String equalsUri) {
        return graph.listObjectsOfProperty(postcondition, p(SH + "property")).toList().stream()
                .filter(RDFNode::isResource).map(RDFNode::asResource)
                .anyMatch(rule -> graph.contains(rule, p(SH + "path"), graph.createResource(pathUri))
                        && graph.contains(rule, p(SH + "equals"), graph.createResource(equalsUri)));
    }
}
