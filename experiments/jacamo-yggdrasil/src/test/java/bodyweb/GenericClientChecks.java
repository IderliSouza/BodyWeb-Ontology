package bodyweb;

import com.sun.net.httpserver.HttpServer;
import com.sun.net.httpserver.HttpExchange;
import java.io.IOException;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicInteger;
import org.apache.jena.rdf.model.Model;
import org.apache.jena.rdf.model.ModelFactory;

/** Local HTTP contract test, independent of the warehouse configuration. */
public final class GenericClientChecks {
    public static void main(String[] args) throws Exception {
        BodyAddressChecks.main(args);
        HttpServer server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        String workspace = "http://127.0.0.1:" + server.getAddress().getPort() +
            "/workspaces/assembly";
        var first = new BodyAddress(workspace, "robot-17");
        var second = new BodyAddress(workspace, "inspect-unit");
        Map<String, String> stored = new ConcurrentHashMap<>();
        AtomicInteger posts = new AtomicInteger();
        server.createContext("/workspaces/assembly", exchange -> {
            String path = exchange.getRequestURI().getPath();
            if (exchange.getRequestMethod().equals("POST") && path.endsWith("/artifacts/")) {
                String slug = exchange.getRequestHeaders().getFirst("Slug");
                if (!"urn:example:publisher".equals(exchange.getRequestHeaders()
                    .getFirst("X-Agent-WebID"))
                        || !("robot-17".equals(slug) || "inspect-unit".equals(slug))) {
                    reply(exchange, 400, "Invalid publication headers");
                    return;
                }
                stored.put(path + slug, new String(exchange.getRequestBody().readAllBytes(),
                    StandardCharsets.UTF_8));
                posts.incrementAndGet();
                reply(exchange, 201, "");
            } else if (path.equals("/workspaces/assembly")) {
                reply(exchange, 200, "<" + workspace + "> <https://purl.org/hmas/contains> <"
                        + first.bodyUri() + ">, <" + second.bodyUri() + ">, <"
                        + workspace + "/artifacts/fixture> .");
            } else if (path.endsWith("/fixture")) {
                reply(exchange, 200,
                    "<" + workspace +
                    "/artifacts/fixture> a <https://www.w3.org/2019/wot/td#Thing> .");
            } else {
                String rdf = stored.get(path);
                reply(exchange, rdf == null ? 404 : 200, rdf == null ? "" : rdf);
            }
        });
        server.start();
        try {
            BodyWebClientArtifact.publishBodyDescription(first, "urn:example:publisher",
                body(first));
            BodyWebClientArtifact.publishBodyDescription(second, "urn:example:publisher",
                body(second));
            BodyWebClientArtifact.publishBodyDescription(first, "urn:example:publisher",
                body(first));
            require(posts.get() == 2, "repeat publication must not create another resource");
            require(BodyWebClientArtifact.discoverBodies(workspace, first.bodyUri())
                .equals(List.of(second.bodyUri())),
                    "discover peer without configured agent names or recipient property");
            require(BodyWebClientArtifact.discoverBodies(workspace, second.bodyUri())
                .equals(List.of(first.bodyUri())),
                    "exclude the calling body by its URI");
        } finally {
            server.stop(0);
        }
        // Run the explicit transport policy using another namespace and host.
        String oldBase = "http://localhost:8080/";
        String newBase = "https://other.example:8443/";
        String vocabulary = newBase + "workspaces/manufacturing/artifacts/terms#";
        String cargoUri = newBase + "workspaces/assembly/artifacts/package";
        String destination = newBase + "workspaces/storage";
        String oldVocabulary = oldBase + "workspaces/warehouse/artifacts/vocabulary#";
        String cargo = Files.readString(Path.of("yggdrasil/data/box.ttl"))
                .replace(oldVocabulary, vocabulary)
                .replace(oldBase + "workspaces/DockA/artifacts/box01", cargoUri)
                .replace(oldBase + "workspaces/DockA", newBase + "workspaces/assembly");
        Model cargoGraph = model(cargo);
        for (String fixture : List.of("charlie", "david")) {
            String bodyUri = newBase + "workspaces/assembly/artifacts/unit-" + fixture;
            String rdf = Files.readString(Path.of("src/main/resources/bodies/" + fixture + ".ttl"))
                    .replace(oldVocabulary, vocabulary)
                    .replace(oldBase + "workspaces/DockA/artifacts/" + fixture + "Body", bodyUri)
                    .replace(oldBase + "workspaces/DockA", newBase + "workspaces/assembly");
            var result = TransportAssessment.evaluateObservableAffordances(model(rdf), cargoGraph,
                bodyUri, cargoUri, destination, vocabulary);
            require(result.recommendedContextMatches() && result.capacityPreconditionSatisfied(),
                "recommended context and capacity precondition under alternative IRIs");
            require(result.destinationPostconditionPatternMatchesGoal() ==
                fixture.equals("charlie"),
                "destination postcondition pattern under alternative IRIs");
            require(result.gripperReachPreconditionSatisfied() == fixture.equals("charlie"),
                    "only Charlie publishes the gripper data and linked SHACL precondition");
            if (fixture.equals("charlie")) {
                require(result.matches(),
                    "reachable cargo enables compatible transport assessment");
                String fartherCargo = cargo.replace("positionXMeters 0.6", "positionXMeters 6.0");
                var far = TransportAssessment.evaluateObservableAffordances(
                        model(rdf), model(fartherCargo), bodyUri, cargoUri, destination,
                            vocabulary);
                require(!far.gripperReachPreconditionSatisfied() && !far.matches(),
                    "out of reach cargo must fail");
                String noFrame = cargo.replace("coordinateFrame <", "differentFrame <");
                var unknown = TransportAssessment.evaluateObservableAffordances(
                        model(rdf), model(noFrame), bodyUri, cargoUri, destination, vocabulary);
                require(!unknown.gripperReachPreconditionSatisfied() && !unknown.matches(),
                        "missing common frame must not count as reachability");
                String noComponent =
                    rdf.replace("bw:hasComponent ex:precisionGripper, ex:motorizedWheels, ex:cameraModule ;",
                        "bw:hasComponent ex:motorizedWheels, ex:cameraModule ;");
                var absent = TransportAssessment.evaluateObservableAffordances(
                        model(noComponent), cargoGraph, bodyUri, cargoUri, destination,
                            vocabulary);
                require(!absent.gripperReachPreconditionSatisfied(),
                    "component must be discoverable through bw:hasComponent");
                String inferredType = rdf.replace("a bw:BodyComponent, sosa:Actuator",
                        "a sosa:Actuator");
                var inferred = TransportAssessment.evaluateObservableAffordances(
                        model(inferredType), cargoGraph, bodyUri, cargoUri, destination,
                            vocabulary);
                require(inferred.gripperReachPreconditionSatisfied(),
                        "the hasComponent link suffices without materialized BodyComponent rdf:type");
            }
        }
        System.out.println("PASS: independent HTTP publication, discovery and transport assessment with alternative resource identities.");
    }

    private static String body(BodyAddress address) {
        return "<" + address.bodyUri() + "> a <https://iderlisouza.github.io/BodyWeb-Ontology/#Body> .\n"
                + "<" + address.bodyUri() + "#agent> <https://iderlisouza.github.io/BodyWeb-Ontology/#hasBody> <" +
                    address.bodyUri() + "> .";
    }

    private static Model model(String turtle) {
        return ModelFactory.createDefaultModel().read(new java.io.StringReader(turtle), null,
            "TURTLE");
    }

    private static void reply(HttpExchange exchange, int code, String text) throws IOException {
        byte[] bytes = text.getBytes(StandardCharsets.UTF_8);
        exchange.getResponseHeaders().set("Content-Type", "text/turtle");
        exchange.sendResponseHeaders(code, bytes.length == 0 ? -1 : bytes.length);
        if (bytes.length > 0) exchange.getResponseBody().write(bytes);
        exchange.close();
    }

    private static void require(boolean ok, String explanation) {
        if (!ok) throw new AssertionError(explanation);
    }
}
