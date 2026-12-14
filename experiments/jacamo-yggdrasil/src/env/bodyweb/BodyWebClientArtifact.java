package bodyweb;

import cartago.Artifact;
import cartago.OPERATION;
import cartago.OpFeedbackParam;
import java.math.BigDecimal;
import java.util.ArrayList;
import java.util.List;
import java.util.Objects;
import org.apache.jena.rdf.model.*;
import org.apache.jena.vocabulary.RDF;
import org.apache.jena.shacl.Shapes;
import org.apache.jena.shacl.ShaclValidator;

/**
 * Read-only RDF HTTP navigation + SHACL Core validation.
 * Supplies evidence to Jason; Jason decides whether Charlie is a candidate.
 */
public class BodyWebClientArtifact extends Artifact {
    private static final String BW = "https://w3id.org/bodyWeb/";
    private static final String HMAS = "https://purl.org/hmas/";
    private static final String DEMO = "http://localhost:8080/workspaces/warehouse/artifacts/vocabulary#";
    private static final String SH = "http://www.w3.org/ns/shacl#";
    private static final String QUDT = "http://qudt.org/schema/qudt/";
    private static final String TD = "https://www.w3.org/2019/wot/td#";
    private final List<String> bodies = new ArrayList<>();

    private static Property p(String uri) { return ResourceFactory.createProperty(uri); }

    private static Model get(String iri) {
        try {
            // HTTP GET; no local TTL and no Python mock server.
            String document = iri.split("#", 2)[0];
            return ModelFactory.createDefaultModel().read(document, "TURTLE");
        } catch (Exception e) {
            throw new IllegalStateException("RDF GET failed: " + iri + ": " + e.getMessage(), e);
        }
    }

    private static Resource requiredResource(Model model, Resource subject, Property predicate) {
        Statement statement = model.getProperty(subject, predicate);
        if (statement == null || !statement.getObject().isResource()) {
            throw new IllegalStateException("Missing RDF link " + predicate + " on " + subject);
        }
        return statement.getResource();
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

    private static boolean conforms(Model data, Model allShapes, Resource shape, Resource focus) {
        Model selected = ModelFactory.createDefaultModel();
        // Copy the shapes graph. Only this one shape is targeted.
        selected.add(allShapes);
        selected.add(shape, p(SH + "targetNode"), focus);
        return ShaclValidator.get().validate(
                Shapes.parse(selected.getGraph()), data.getGraph()).conforms();
    }

    /**
     * Read DockA's hmas:contains links, then GET each contained resource and
     * identify bw:Body individuals. Nothing is hard-coded about Charlie here.
     */
    @OPERATION
    public void scanWorkspace(String workspaceUri, OpFeedbackParam<Integer> count) {
        bodies.clear();
        Model dock = get(workspaceUri);
        Resource workspace = dock.createResource(workspaceUri);
        StmtIterator it = dock.listStatements(workspace, p(HMAS + "contains"), (RDFNode) null);
        while (it.hasNext()) {
            RDFNode candidate = it.nextStatement().getObject();
            if (!candidate.isURIResource()) continue;
            String candidateUri = candidate.asResource().getURI();
            Model resourceGraph = get(candidateUri);
            if (resourceGraph.contains(resourceGraph.createResource(candidateUri),
                    RDF.type, resourceGraph.createResource(BW + "Body"))) {
                bodies.add(candidateUri);
            }
        }
        count.set(bodies.size());
    }

    @OPERATION
    public void bodyAt(int index, OpFeedbackParam<String> body) {
        body.set(bodies.get(index));
    }

    /**
     * Route the selected RDF body to its JaCaMo recipient using an explicit
     * demo-only RDF identifier. Discovery/eligibility remains name-independent.
     * This is local Jason communication, not an HTTP WoT action or a
     * Yggdrasil-side running agent.
     */
    @OPERATION
    public void agentForBody(String bodyUri, OpFeedbackParam<String> agentName) {
        Model bodyGraph = get(bodyUri);
        Resource body = bodyGraph.createResource(bodyUri);
        Statement binding = bodyGraph.getProperty(body, p(DEMO + "jasonAgentName"));
        if (binding == null || !binding.getObject().isLiteral()) {
            throw new IllegalStateException("Body has no JaCaMo recipient binding: " + bodyUri);
        }
        String recipient = binding.getString();
        if (!recipient.matches("[a-z][a-z0-9_]*")) {
            throw new IllegalStateException("Invalid JaCaMo recipient: " + recipient);
        }
        agentName.set(recipient);
    }

    /**
     * Context: SHACL of the signifier against cargo.
     * Capacity: a SHACL precondition evaluated on projected numbers from RDF.
     * GoalMatch: explicit recognition of the described destination equality shape.
     * No assumption about Charlie accepting/executing a task.
     */
    @OPERATION
    public void assess(String bodyUri, String cargoUri, String destinationUri,
                       OpFeedbackParam<Boolean> contextOut,
                       OpFeedbackParam<Boolean> capacityOut,
                       OpFeedbackParam<Boolean> goalOut) {
        Model bodyGraph = get(bodyUri);
        Model cargoGraph = get(cargoUri);
        Model data = ModelFactory.createDefaultModel().add(bodyGraph).add(cargoGraph);
        Resource body = data.createResource(bodyUri);
        Resource cargo = data.createResource(cargoUri);

        Resource signifier = requiredResource(bodyGraph, body, p(HMAS + "exposesSignifier"));
        Resource context = requiredResource(bodyGraph, signifier, p(BW + "recommendsContext"));
        boolean contextOk = conforms(data, bodyGraph, context, cargo);

        boolean capacityOk = false, goalMatch = false;
        StmtIterator affordances = bodyGraph.listStatements(signifier, p(BW + "signifies"),
                (RDFNode) null);
        while (affordances.hasNext()) {
            RDFNode target = affordances.nextStatement().getObject();
            if (!target.isResource()) continue;
            Resource affordance = target.asResource();
            if (!bodyGraph.contains(affordance, RDF.type, bodyGraph.createResource(BW + "ObservableAffordance"))) {
                continue; // Ignore TD InteractionAffordances (e.g. SendMessage).
            }
            StmtIterator postIt = bodyGraph.listStatements(affordance, p(BW + "hasPostcondition"),
                    (RDFNode) null);
            while (postIt.hasNext()) {
                Resource post = postIt.nextStatement().getResource();
                StmtIterator props = bodyGraph.listStatements(post, p(SH + "property"), (RDFNode) null);
                while (props.hasNext()) {
                    Resource rule = props.nextStatement().getResource();
                    if (bodyGraph.contains(rule, p(SH + "path"),
                            bodyGraph.createResource(DEMO + "currentWorkspace")) &&
                        bodyGraph.contains(rule, p(SH + "equals"),
                            bodyGraph.createResource(DEMO + "destination"))) {
                        goalMatch = true;
                    }
                }
            }

            // Client-side binding: SHACL Core does not automatically join two RDF graphs.
            Resource ability = requiredResource(bodyGraph, body, p(BW + "hasAbility"));
            BigDecimal max = kg(bodyGraph, ability, p(DEMO + "payloadCapacity"));
            BigDecimal weight = kg(cargoGraph, cargo, p(DEMO + "mass"));
            Resource pre = requiredResource(bodyGraph, affordance, p(BW + "hasPrecondition"));

            Model assessment = ModelFactory.createDefaultModel().add(data);
            Resource focus = assessment.createResource("urn:bodyweb:bob:assessment");
            assessment.add(focus, p(DEMO + "executor"), body);
            assessment.add(focus, p(DEMO + "cargo"), cargo);
            assessment.add(focus, p(DEMO + "capacityKg"),
                    assessment.createTypedLiteral(max));
            assessment.add(focus, p(DEMO + "cargoMassKg"),
                    assessment.createTypedLiteral(weight));
            capacityOk = conforms(assessment, bodyGraph, pre, focus);
        }
        contextOut.set(contextOk);
        capacityOut.set(capacityOk);
        goalOut.set(goalMatch);
    }
}
