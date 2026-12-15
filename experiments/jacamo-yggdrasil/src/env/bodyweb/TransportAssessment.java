package bodyweb;

import java.math.BigDecimal;
import org.apache.jena.rdf.model.*;
import org.apache.jena.vocabulary.RDF;
import static bodyweb.BodyWebClientArtifact.*;

/**
 * Example assessment policy for a mass-constrained transport task.
 * Domain property names belong to this policy, while their namespace and all
 * resource identities are supplied by the caller. Not a generic goal reasoner.
 */
final class TransportAssessment {
    private static final String QUDT = "http://qudt.org/schema/qudt/";

    record Result(boolean context, boolean capacity, boolean goalMatch) {
        boolean matches() { return context && capacity && goalMatch; }
        int score() { return (context ? 1 : 0) + (capacity ? 1 : 0) + (goalMatch ? 1 : 0); }
    }

    static Result evaluate(Model bodyGraph, Model cargoGraph, String bodyUri, String cargoUri,
                           String destinationUri, String vocabulary) {
        Model data = ModelFactory.createDefaultModel().add(bodyGraph).add(cargoGraph);
        Resource body = data.createResource(bodyUri);
        Resource cargo = data.createResource(cargoUri);
        Resource destination = data.createResource(destinationUri);
        Result best = new Result(false, false, false);

        StmtIterator signifiers = bodyGraph.listStatements(body, p(HMAS + "exposesSignifier"), (RDFNode) null);
        while (signifiers.hasNext()) {
            RDFNode node = signifiers.nextStatement().getObject();
            if (!node.isResource()) continue;
            Resource signifier = node.asResource();
            Statement context = bodyGraph.getProperty(signifier, p(BW + "recommendsContext"));
            boolean contextOk = context != null && context.getObject().isResource()
                    && conforms(data, bodyGraph, context.getResource(), cargo);
            StmtIterator targets = bodyGraph.listStatements(signifier, p(BW + "signifies"), (RDFNode) null);
            while (targets.hasNext()) {
                RDFNode target = targets.nextStatement().getObject();
                if (!target.isResource()) continue;
                Resource affordance = target.asResource();
                if (!bodyGraph.contains(affordance, RDF.type, bodyGraph.createResource(BW + "ObservableAffordance"))) {
                    continue;
                }
                boolean goalMatch = matchesDestination(bodyGraph, affordance, vocabulary);
                boolean capacityOk = matchesCapacity(bodyGraph, cargoGraph, data, body, cargo, destination, affordance, vocabulary);
                // All evidence must describe the same signifier and affordance.
                Result current = new Result(contextOk, capacityOk, goalMatch);
                if (current.matches()) return current;
                if (current.score() > best.score()) best = current;
            }
        }
        return best;
    }

    private static boolean matchesDestination(Model graph, Resource affordance, String vocabulary) {
        StmtIterator posts = graph.listStatements(affordance, p(BW + "hasPostcondition"), (RDFNode) null);
        while (posts.hasNext()) {
            RDFNode post = posts.nextStatement().getObject();
            if (!post.isResource()) continue;
            StmtIterator rules = graph.listStatements(post.asResource(), p(SH + "property"), (RDFNode) null);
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

    private static boolean matchesCapacity(Model graph, Model cargoGraph, Model data,
            Resource body, Resource cargo, Resource destination, Resource affordance, String vocabulary) {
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
            StmtIterator pres = graph.listStatements(affordance, p(BW + "hasPrecondition"), (RDFNode) null);
            while (pres.hasNext()) {
                RDFNode pre = pres.nextStatement().getObject();
                if (!pre.isResource()) continue;
                // Validate only the capacity shape; route/priority etc. need other data.
                StmtIterator rules = graph.listStatements(pre.asResource(), p(SH + "property"), (RDFNode) null);
                while (rules.hasNext()) {
                    RDFNode rule = rules.nextStatement().getObject();
                    if (rule.isResource() && graph.contains(rule.asResource(), p(SH + "path"),
                            graph.createResource(vocabulary + "cargoMassKg")) &&
                            graph.contains(rule.asResource(), p(SH + "lessThanOrEquals"),
                            graph.createResource(vocabulary + "capacityKg")) &&
                            conforms(assessment, graph, pre.asResource(), focus)) return true;
                }
            }
        }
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
