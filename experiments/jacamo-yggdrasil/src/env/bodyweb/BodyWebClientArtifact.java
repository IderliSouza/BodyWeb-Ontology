package bodyweb;

import cartago.Artifact;
import cartago.OPERATION;
import cartago.OpFeedbackParam;
import java.math.BigDecimal;
import java.io.InputStream;
import java.io.IOException;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.LinkedHashSet;
import java.util.Set;
import java.util.ArrayList;
import java.util.List;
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
    private final List<String> bodies = new ArrayList<>();
    private static final String DOCK = "http://localhost:8080/workspaces/DockA";
    private static final HttpClient HTTP = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(5)).build();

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
     * Resolve the RDF resource for the owner of an individual BodyArtifact.
     */
    static String bodyUriFor(String owner) {
        if (!Set.of("bob", "charlie", "david").contains(owner)) {
            throw new IllegalArgumentException("Unrecognized agent: " + owner);
        }
        return DOCK + "/artifacts/" + owner + "Body";
    }

    /**
     * Publish the owned body description after the agent joins JaCaMo.
     * Invoked by the individual BodyArtifact, not exposed as an operation
     * on the shared discovery artifact.
     */
    static void publishOwnedBody(String bodyURI) {
        String agentName = Set.of("bob", "charlie", "david").stream()
                .filter(owner -> bodyUriFor(owner).equals(bodyURI))
                .findFirst()
                .orElseThrow(() -> new IllegalArgumentException("Unrecognized body URI: " + bodyURI));
        String artifactName = agentName + "Body";
        String uri = bodyURI;
        String resource = "/bodies/" + agentName + ".ttl";
        try (InputStream input = BodyWebClientArtifact.class.getResourceAsStream(resource)) {
            if (input == null) throw new IllegalStateException("Missing agent body resource: " + resource);
            String turtle = new String(input.readAllBytes(), StandardCharsets.UTF_8);
            Model expected = ModelFactory.createDefaultModel();
            expected.read(new java.io.StringReader(turtle), uri, "TURTLE");
            if (!expected.contains(expected.createResource(uri), RDF.type,
                    expected.createResource(BW + "Body"))) {
                throw new IllegalStateException("Published payload is missing bw:Body: " + uri);
            }

            // Repeat entry should not silently create an artifact with a random slug.
            HttpRequest check = HttpRequest.newBuilder(URI.create(uri))
                    .timeout(Duration.ofSeconds(10)).header("Accept", "text/turtle").GET().build();
            HttpResponse<String> current = HTTP.send(check, HttpResponse.BodyHandlers.ofString());
            if (current.statusCode() == 404) {
                HttpRequest create = HttpRequest.newBuilder(URI.create(DOCK + "/artifacts/"))
                        .timeout(Duration.ofSeconds(20))
                        .header("Content-Type", "text/turtle")
                        .header("Accept", "text/turtle")
                        .header("X-Agent-WebID", "urn:bodyweb:agent:" + agentName)
                        .header("Slug", artifactName)
                        .POST(HttpRequest.BodyPublishers.ofString(turtle, StandardCharsets.UTF_8))
                        .build();
                HttpResponse<String> response = HTTP.send(create, HttpResponse.BodyHandlers.ofString());
                if (response.statusCode() != 201) {
                    throw new IllegalStateException("Yggdrasil POST failed for " + uri +
                            ": HTTP " + response.statusCode() + ": " + response.body());
                }
            } else if (current.statusCode() != 200) {
                throw new IllegalStateException("Yggdrasil GET failed for " + uri + ": HTTP " +
                        current.statusCode());
            }
            Model stored = get(uri);
            // Graph equality ignores blank node labels and Turtle formatting.
            // Any generated management triples (or missing triples) fail publication.
            if (!expected.isIsomorphicWith(stored)) {
                throw new IllegalStateException("Server RDF differs from the owned body at " + uri
                        + " (expected " + expected.size() + " triples, received " + stored.size() + ")");
            }
        } catch (IOException | InterruptedException e) {
            if (e instanceof InterruptedException) Thread.currentThread().interrupt();
            throw new IllegalStateException("Agent " + agentName + " could not publish body", e);
        }
    }

    /**
     * Read DockA's hmas:contains links, then GET each contained resource and
     * identify bw:Body individuals. Nothing is hard-coded about Charlie here.
     */
    @OPERATION
    public void scanWorkspace(String workspaceUri, String observerAgent,
                              OpFeedbackParam<Integer> count) {
        bodies.clear();
        Model dock = get(workspaceUri);
        // BodyWeb bodies are contained by their canonical body URI. Generic
        // artifacts may still use #artifact; normalize those for HTTP GET.
        Set<String> candidateUris = new LinkedHashSet<>();
        StmtIterator contained = dock.listStatements(null, p(HMAS + "contains"), (RDFNode) null);
        while (contained.hasNext()) {
            Statement link = contained.nextStatement();
            if (!link.getSubject().isURIResource()) continue;
            String owner = link.getSubject().getURI();
            if (!owner.equals(workspaceUri) && !owner.equals(workspaceUri + "#workspace")) continue;
            if (!link.getObject().isURIResource()) continue;
            String candidateUri = link.getResource().getURI();
            if (candidateUri.endsWith("#artifact")) {
                candidateUri = candidateUri.substring(0, candidateUri.length() - "#artifact".length());
            }
            candidateUris.add(candidateUri);
        }
        for (String candidateUri : candidateUris) {
            Model bodyGraph = get(candidateUri);
            Resource candidateBody = bodyGraph.createResource(candidateUri);
            if (!bodyGraph.contains(candidateBody, RDF.type,
                    bodyGraph.createResource(BW + "Body"))) {
                continue;
            }
            // Bob's own body is also published in the workspace; a supervisor
            // must not assess its own non-transport body as a collaborator.
            Statement recipient = bodyGraph.getProperty(candidateBody, p(DEMO + "jasonAgentName"));
            if (recipient != null && recipient.getObject().isLiteral()
                    && observerAgent.equals(recipient.getString())) {
                continue;
            }
            // The description must expose an agent-to-body link. This also
            // lets external agents navigate back from body RDF to its owner.
            StmtIterator owners = bodyGraph.listStatements(null, p(BW + "hasBody"), candidateBody);
            if (!owners.hasNext()) {
                throw new IllegalStateException("Body has no RDF agent association: " + candidateUri);
            }
            // Workspace location is part of the RDF model, not Java fields.
            if (!bodyGraph.contains(candidateBody, p(BW + "hasLocation"),
                    bodyGraph.createResource(workspaceUri))) {
                throw new IllegalStateException("Body location does not match workspace: " + candidateUri);
            }
            bodies.add(candidateUri);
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
        Resource destination = data.createResource(destinationUri);

        // Yggdrasil enriches a POSTed body with its own operational signifiers
        // (e.g. #updateArtifact). Never assume the first hmas:exposesSignifier
        // is an agent-authored BodyWeb affordance: RDF statement order is not
        // deterministic and the platform signifier has no recommended context.
        Resource signifier = null;
        StmtIterator signifiers = bodyGraph.listStatements(
                body, p(HMAS + "exposesSignifier"), (RDFNode) null);
        while (signifiers.hasNext()) {
            RDFNode candidate = signifiers.nextStatement().getObject();
            if (!candidate.isResource()) continue;
            Resource resource = candidate.asResource();
            if (bodyGraph.contains(resource, p(BW + "recommendsContext")) &&
                    bodyGraph.contains(resource, p(BW + "signifies"))) {
                signifier = resource;
                break;
            }
        }
        if (signifier == null) {
            throw new IllegalStateException(
                    "No BodyWeb signifier with context and affordance on " + bodyUri);
        }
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
            // A SAMOD body can advertise multiple abilities. RDF order is
            // arbitrary; only a carrying ability with payloadCapacity is
            // suitable for this mass/capacity constraint.
            Resource carryingAbility = null;
            StmtIterator abilities = bodyGraph.listStatements(
                    body, p(BW + "hasAbility"), (RDFNode) null);
            while (abilities.hasNext()) {
                RDFNode candidate = abilities.nextStatement().getObject();
                if (candidate.isResource() && bodyGraph.contains(
                        candidate.asResource(), p(DEMO + "payloadCapacity"))) {
                    carryingAbility = candidate.asResource();
                    break;
                }
            }
            if (carryingAbility == null) {
                throw new IllegalStateException(
                        "No carrying ability with demo:payloadCapacity on " + bodyUri);
            }
            BigDecimal max = kg(bodyGraph, carryingAbility, p(DEMO + "payloadCapacity"));
            BigDecimal weight = kg(cargoGraph, cargo, p(DEMO + "mass"));
            Resource pre = requiredResource(bodyGraph, affordance, p(BW + "hasPrecondition"));

            Model assessment = ModelFactory.createDefaultModel().add(data);
            Resource focus = assessment.createResource("urn:bodyweb:bob:assessment");
            assessment.add(focus, p(DEMO + "executor"), body);
            assessment.add(focus, p(DEMO + "cargo"), cargo);
            assessment.add(focus, p(DEMO + "destination"), destination);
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
