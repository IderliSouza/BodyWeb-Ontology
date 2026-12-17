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
        String workspace = "http://127.0.0.1:" + server.getAddress().getPort() + "/workspaces/assembly";
        var first = new BodyAddress(workspace, "robot-17");
        var second = new BodyAddress(workspace, "inspect-unit");
        Map<String, String> stored = new ConcurrentHashMap<>();
        AtomicInteger posts = new AtomicInteger();
        server.createContext("/workspaces/assembly", exchange -> {
            String path = exchange.getRequestURI().getPath();
            if (exchange.getRequestMethod().equals("POST") && path.endsWith("/artifacts/")) {
                String slug = exchange.getRequestHeaders().getFirst("Slug");
                if (!"urn:example:publisher".equals(exchange.getRequestHeaders().getFirst("X-Agent-WebID"))
                        || !("robot-17".equals(slug) || "inspect-unit".equals(slug))) {
                    reply(exchange, 400, "Invalid publication headers");
                    return;
                }
                stored.put(path + slug, new String(exchange.getRequestBody().readAllBytes(), StandardCharsets.UTF_8));
                posts.incrementAndGet();
                reply(exchange, 201, "");
            } else if (path.equals("/workspaces/assembly")) {
                reply(exchange, 200, "<" + workspace + "> <https://purl.org/hmas/contains> <"
                        + first.bodyUri() + ">, <" + second.bodyUri() + ">, <"
                        + workspace + "/artifacts/fixture> .");
            } else if (path.endsWith("/fixture")) {
                reply(exchange, 200, "<" + workspace + "/artifacts/fixture> a <https://www.w3.org/2019/wot/td#Thing> .");
            } else {
                String rdf = stored.get(path);
                reply(exchange, rdf == null ? 404 : 200, rdf == null ? "" : rdf);
            }
        });
        server.start();
        try {
            BodyWebClientArtifact.publishBodyDescription(first, "urn:example:publisher", body(first));
            BodyWebClientArtifact.publishBodyDescription(second, "urn:example:publisher", body(second));
            BodyWebClientArtifact.publishBodyDescription(first, "urn:example:publisher", body(first));
            require(posts.get() == 2, "repeat publication must not create another resource");
            require(BodyWebClientArtifact.discoverBodies(workspace, first.bodyUri()).equals(List.of(second.bodyUri())),
                    "discover peer without configured agent names or recipient property");
            require(BodyWebClientArtifact.discoverBodies(workspace, second.bodyUri()).equals(List.of(first.bodyUri())),
                    "exclude the calling body by its URI");
        } finally {
            server.stop(0);
        }
        // Run the generic evaluator using another namespace, host and property names.
        String oldBase = "http://localhost:8080/";
        String newBase = "https://other.example:8443/";
        String vocabulary = newBase + "workspaces/manufacturing/artifacts/terms#";
        String cargoUri = newBase + "workspaces/assembly/artifacts/package";
        String destination = newBase + "workspaces/storage";
        String oldVocabulary = oldBase + "workspaces/warehouse/artifacts/vocabulary#";
        String cargo = Files.readString(Path.of("yggdrasil/data/box.ttl"))
                .replace(oldVocabulary, vocabulary).replace(oldBase + "workspaces/DockA/artifacts/box01", cargoUri)
                .replace("demo:mass", "demo:measuredQuantity");
        Model cargoGraph = model(cargo);
        for (String fixture : List.of("charlie", "david")) {
            String bodyUri = newBase + "workspaces/assembly/artifacts/unit-" + fixture;
            String rdf = Files.readString(Path.of("src/main/resources/bodies/" + fixture + ".ttl"))
                    .replace(oldVocabulary, vocabulary)
                    .replace("demo:mass", "demo:measuredQuantity").replace("demo:payloadCapacity", "demo:limit")
                    .replace(oldBase + "workspaces/DockA/artifacts/" + fixture + "Body", bodyUri)
                    .replace(oldBase + "workspaces/DockA", newBase + "workspaces/assembly");
            var result = ObservableAffordanceAssessment.evaluate(model(rdf), cargoGraph, bodyUri, cargoUri,
                    destination, vocabulary + "executor", vocabulary + "cargo",
                    vocabulary + "destination", vocabulary + "currentWorkspace");
            require(result.recommendedContextMatches() && result.preconditionsSatisfied(), "recommended context and discovered preconditions under alternative IRIs");
            require(result.destinationPostconditionPatternMatchesGoal() == fixture.equals("charlie"), "destination postcondition pattern under alternative IRIs");
            for (String invalidCargo : List.of(cargo.replace("15.0", "25.0"),
                    cargo.replace("unit:KiloGM", "unit:GM"),
                    cargo.replace("qudt:numericValue 15.0 ;", ""))) {
                var invalid = ObservableAffordanceAssessment.evaluate(model(rdf), model(invalidCargo),
                        bodyUri, cargoUri, destination, vocabulary + "executor", vocabulary + "cargo",
                        vocabulary + "destination", vocabulary + "currentWorkspace");
                require(!invalid.preconditionsSatisfied(), "excess mass, mismatched unit or missing value rejects capacity");
            }
        }
        checkUnknownPreconditions();
        LlmAdvisorChecks.main(args);
        System.out.println("PASS: independent HTTP publication, discovery and generic condition assessment.");
    }

    private static void checkUnknownPreconditions() {
        String ns = "urn:inspection:";
        String body = ns + "unit";
        String thing = ns + "product";
        Model descriptions = model("""
                @prefix bw: <https://w3id.org/bodyWeb/> .
                @prefix hmas: <https://purl.org/hmas/> .
                @prefix sh: <http://www.w3.org/ns/shacl#> .
                @prefix ex: <urn:inspection:> .
                ex:unit a bw:Body ; hmas:exposesSignifier ex:signal .
                ex:signal bw:recommendsContext ex:relevant ; bw:signifies ex:inspection .
                ex:relevant a sh:NodeShape ; sh:property [
                    sh:path ex:awaitsInspection ; sh:hasValue true ] .
                ex:inspection a bw:ObservableAffordance ;
                    bw:hasPrecondition ex:temperature, ex:quality ;
                    bw:hasPostcondition ex:goal .
                ex:temperature a bw:Precondition, sh:NodeShape ; sh:property [
                    sh:path (ex:object ex:temperatureC) ; sh:minCount 1 ; sh:maxExclusive 40 ] .
                ex:quality a bw:Precondition, sh:NodeShape ; sh:property [
                    sh:path (ex:object ex:quality) ; sh:hasValue "ready" ] .
                ex:goal a bw:Postcondition, sh:NodeShape ; sh:property [
                    sh:path ex:goalProperty ; sh:equals ex:desiredValue ] .
                """);
        for (String temperature : List.of("25", "45", "")) {
            for (String quality : List.of("ready", "blocked")) {
                Model facts = model("@prefix ex: <urn:inspection:> . ex:product ex:awaitsInspection true ; ex:quality \""
                        + quality + "\" . " + (temperature.isEmpty() ? "" : "ex:product ex:temperatureC " + temperature + " ."));
                var result = ObservableAffordanceAssessment.evaluate(descriptions, facts, body, thing,
                        ns + "target", ns + "observerRole", ns + "object",
                        ns + "desiredValue", ns + "goalProperty");
                require(result.recommendedContextMatches(), "new vocabulary context discovered");
                require(result.preconditionsSatisfied() == (temperature.equals("25") && quality.equals("ready")),
                        "all unknown conditions must conform, including missing and failing data");
                require(result.destinationPostconditionPatternMatchesGoal(), "configured goal pattern");
            }
        }
    }

    private static String body(BodyAddress address) {
        return "<" + address.bodyUri() + "> a <https://w3id.org/bodyWeb/Body> .\n"
                + "<" + address.bodyUri() + "#agent> <https://w3id.org/bodyWeb/hasBody> <" + address.bodyUri() + "> .";
    }

    private static Model model(String turtle) {
        return ModelFactory.createDefaultModel().read(new java.io.StringReader(turtle), null, "TURTLE");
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
