package bodyweb;

import cartago.Artifact;
import cartago.OPERATION;
import cartago.OpFeedbackParam;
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
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.List;
import org.apache.jena.rdf.model.*;
import org.apache.jena.vocabulary.RDF;
import org.apache.jena.shacl.Shapes;
import org.apache.jena.query.QueryFactory;
import org.apache.jena.sparql.algebra.Algebra;
import org.apache.jena.sparql.algebra.OpVisitorBase;
import org.apache.jena.sparql.algebra.OpWalker;
import org.apache.jena.sparql.algebra.op.OpService;
import org.apache.jena.shacl.ShaclValidator;

/**
 * HTTP publication and discovery of RDF body descriptions, plus SHACL assessment.
 * Supplies evidence about signaled observable affordances to Jason;
 * the observing agent decides whether to request collaboration.
 */
public class BodyWebClientArtifact extends Artifact {
    static final String BW = "https://w3id.org/bodyWeb/";
    static final String HMAS = "https://purl.org/hmas/";
    static final String SH = "http://www.w3.org/ns/shacl#";
    private final Map<String, List<String>> discoveredBodiesByObserver = new ConcurrentHashMap<>();
    private static final HttpClient HTTP = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(5)).build();

    static Property p(String uri) { return ResourceFactory.createProperty(uri); }

    static Model retrieveRdf(String iri) {
        try {
            // HTTP GET; no local TTL and no Python mock server.
            String document = iri.split("#", 2)[0];
            return ModelFactory.createDefaultModel().read(document, "TURTLE");
        } catch (Exception e) {
            throw new IllegalStateException("RDF GET failed: " + iri + ": " + e.getMessage(), e);
        }
    }

    static Resource requiredResource(Model model, Resource subject, Property predicate) {
        Statement statement = model.getProperty(subject, predicate);
        if (statement == null || !statement.getObject().isResource()) {
            throw new IllegalStateException("Missing RDF link " + predicate + " on " + subject);
        }
        return statement.getResource();
    }

    static boolean conformsToShape(Model data, Model allShapes, Resource shape, Resource focus) {
        Model selected = ModelFactory.createDefaultModel();
        // Validate the discovered shape against the supplied focus, not other explicit targets.
        selected.add(allShapes);
        for (String target : List.of("targetNode", "targetClass", "targetSubjectsOf", "targetObjectsOf", "target")) {
            selected.removeAll(null, p(SH + target), null);
        }
        if (!selected.contains(shape, RDF.type, selected.createResource(SH + "NodeShape"))
                && !selected.contains(shape, RDF.type, selected.createResource(SH + "PropertyShape"))) {
            return false; // no evaluable shape description in the retrieved graph
        }
        if (selected.contains(shape, p(SH + "deactivated"), selected.createTypedLiteral(true))) return false;
        // SHACL-SPARQL constraints operate only on the local assessment graph.
        // Do not allow arbitrary federation or external dataset clauses from body descriptions.
        for (RDFNode node : selected.listObjectsOfProperty(p(SH + "select")).toList()) {
            if (!node.isLiteral()) throw new IllegalStateException("Invalid SHACL SELECT");
            var query = QueryFactory.create(node.asLiteral().getString());
            if (!query.isSelectType() || query.hasDatasetDescription()) {
                throw new IllegalStateException("Expected a local SHACL SELECT query");
            }
            OpWalker.walk(Algebra.compile(query), new OpVisitorBase() {
                @Override public void visit(OpService op) {
                    throw new IllegalStateException("Remote SERVICE is not allowed in assessment shapes");
                }
            });
        }
        selected.add(shape, p(SH + "targetNode"), focus);
        return ShaclValidator.get().validate(
                Shapes.parse(selected.getGraph()), data.getGraph()).conforms();
    }

    /** Publish the individual body at its configured Web address. */
    static void publishBodyDescription(BodyAddress address, String publisherWebId, String turtle) {
        String uri = address.bodyUri();
        try {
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
                HttpRequest create = HttpRequest.newBuilder(URI.create(address.collectionUri()))
                        .timeout(Duration.ofSeconds(20))
                        .header("Content-Type", "text/turtle")
                        .header("Accept", "text/turtle")
                        .header("X-Agent-WebID", publisherWebId)
                        .header("Slug", address.slug())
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
            Model stored = retrieveRdf(uri);
            // Graph equality ignores blank node labels and Turtle formatting.
            // Any generated management triples (or missing triples) fail publication.
            if (!expected.isIsomorphicWith(stored)) {
                throw new IllegalStateException("Server RDF differs from the owned body at " + uri
                        + " (expected " + expected.size() + " triples, received " + stored.size() + ")");
            }
        } catch (IOException | InterruptedException e) {
            if (e instanceof InterruptedException) Thread.currentThread().interrupt();
            throw new IllegalStateException("Could not publish body " + uri, e);
        }
    }

    /** Discover bodies through workspace containment, excluding the observer's own URI. */
    @OPERATION
    public void discoverBodiesInWorkspace(String workspaceUri, String observerBodyUri,
                              OpFeedbackParam<Integer> count) {
        List<String> found = discoverBodies(workspaceUri, observerBodyUri);
        discoveredBodiesByObserver.put(observerBodyUri, found);
        count.set(found.size());
    }

    static List<String> discoverBodies(String workspaceUri, String observerBodyUri) {
        workspaceUri = BodyAddress.normalizeWorkspace(workspaceUri);
        List<String> bodies = new ArrayList<>();
        Model workspace = retrieveRdf(workspaceUri);
        // BodyWeb bodies are contained by their canonical body URI. Generic
        // artifacts may still use #artifact; normalize those for HTTP GET.
        Set<String> candidateUris = new LinkedHashSet<>();
        StmtIterator contained = workspace.listStatements(null, p(HMAS + "contains"), (RDFNode) null);
        while (contained.hasNext()) {
            Statement link = contained.nextStatement();
            if (!link.getSubject().isURIResource()) continue;
            String containingWorkspaceUri = link.getSubject().getURI();
            if (!containingWorkspaceUri.equals(workspaceUri) && !containingWorkspaceUri.equals(workspaceUri + "#workspace")) continue;
            if (!link.getObject().isURIResource()) continue;
            String candidateUri = link.getResource().getURI();
            if (candidateUri.endsWith("#artifact")) {
                candidateUri = candidateUri.substring(0, candidateUri.length() - "#artifact".length());
            }
            candidateUris.add(candidateUri);
        }
        for (String candidateUri : candidateUris) {
            Model bodyGraph = retrieveRdf(candidateUri);
            Resource candidateBody = bodyGraph.createResource(candidateUri);
            if (!bodyGraph.contains(candidateBody, RDF.type,
                    bodyGraph.createResource(BW + "Body"))) {
                continue;
            }
            if (candidateUri.equals(observerBodyUri)) {
                continue;
            }
            // The description must expose an agent-to-body link. This also
            // lets external agents identify the observable agent associated with the body.
            StmtIterator associatedAgents = bodyGraph.listStatements(null, p(BW + "hasBody"), candidateBody);
            if (!associatedAgents.hasNext()) {
                throw new IllegalStateException("Body has no RDF agent association: " + candidateUri);
            }
            // Containment is enough; check a published location if one is supplied.
            if (bodyGraph.contains(candidateBody, p(BW + "hasLocation")) &&
                    !bodyGraph.contains(candidateBody, p(BW + "hasLocation"),
                    bodyGraph.createResource(workspaceUri))) {
                throw new IllegalStateException("Body location does not match workspace: " + candidateUri);
            }
            bodies.add(candidateUri);
        }
        return List.copyOf(bodies);
    }

    @OPERATION
    public void discoveredBodyAt(String observerBodyUri, int index, OpFeedbackParam<String> discoveredBodyUri) {
        List<String> found = discoveredBodiesByObserver.get(observerBodyUri);
        if (found == null) throw new IllegalStateException("No discovered bodies for " + observerBodyUri);
        discoveredBodyUri.set(found.get(index));
    }

    /**
     * Route the selected RDF body to its JaCaMo recipient using an explicit
     * demo-only RDF identifier. Body discovery and affordance assessment remain name-independent.
     * This is local Jason communication, not an HTTP WoT action or a
     * Yggdrasil-side running agent.
     */
    @OPERATION
    public void resolveJasonRecipientForBody(String bodyUri, String recipientPropertyUri, OpFeedbackParam<String> agentName) {
        Model bodyGraph = retrieveRdf(bodyUri);
        Resource body = bodyGraph.createResource(bodyUri);
        Statement binding = bodyGraph.getProperty(body, p(recipientPropertyUri));
        if (binding == null || !binding.getObject().isLiteral()) {
            throw new IllegalStateException("Body has no JaCaMo recipient binding: " + bodyUri);
        }
        String recipient = binding.getString();
        if (recipient.isBlank()) {
            throw new IllegalStateException("Invalid JaCaMo recipient: " + recipient);
        }
        agentName.set(recipient);
    }

    /** Assess signaled observable affordances using task bindings and a configured goal pattern. */
    @OPERATION
    public void assessObservableAffordances(String bodyUri, String thingUri, String destinationUri,
                       String bodyRole, String thingRole, String destinationRole, String goalPath,
                       OpFeedbackParam<Boolean> recommendedContextMatchesOut,
                       OpFeedbackParam<Boolean> preconditionsSatisfiedOut,
                       OpFeedbackParam<Boolean> destinationPostconditionPatternMatchesGoalOut) {
        var result = ObservableAffordanceAssessment.evaluate(retrieveRdf(bodyUri), retrieveRdf(thingUri),
                bodyUri, thingUri, destinationUri, bodyRole, thingRole, destinationRole, goalPath);
        recommendedContextMatchesOut.set(result.recommendedContextMatches());
        preconditionsSatisfiedOut.set(result.preconditionsSatisfied());
        destinationPostconditionPatternMatchesGoalOut.set(result.destinationPostconditionPatternMatchesGoal());
    }
    /** Verify only the specific observable affordance chosen by the LLM; no automatic fallback. */
    @OPERATION
    public void verifyProposedAffordance(String bodyUri, String affordanceUri, String thingUri,
                       String destinationUri, String bodyRole, String thingRole, String destinationRole,
                       String goalPath, OpFeedbackParam<Boolean> supported) {
        Model body = retrieveRdf(bodyUri);
        if (!LlmReasoningArtifact.signals(body, bodyUri, affordanceUri)) {
            supported.set(false);
            return;
        }
        // Filter a private copy, not the published body; otherwise a different affordance
        // could accidentally satisfy the checks for the model-selected affordance.
        var otherLinks = body.listStatements(null, p(BW + "signifies"), (RDFNode) null)
                .toList().stream()
                .filter(link -> !link.getObject().equals(body.createResource(affordanceUri))).toList();
        body.remove(otherLinks);
        var result = ObservableAffordanceAssessment.evaluate(body, retrieveRdf(thingUri),
                bodyUri, thingUri, destinationUri, bodyRole, thingRole, destinationRole, goalPath);
        supported.set(result.matches());
    }

}
