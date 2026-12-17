package bodyweb;

import com.google.gson.*;
import com.sun.net.httpserver.HttpServer;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.util.Map;
import java.util.concurrent.atomic.AtomicReference;
import org.apache.jena.rdf.model.*;

public final class LlmAdvisorChecks {
    public static void main(String[] args) throws Exception {
        String uri = "urn:test:agent-body";
        String affordance = "urn:test:possibility";
        String task = "test_task";
        Model graph = ModelFactory.createDefaultModel().read(new java.io.StringReader("""
                @prefix bw: <https://w3id.org/bodyWeb/> .
                @prefix hmas: <https://purl.org/hmas/> .
                @prefix ex: <urn:test:> .
                ex:agent-body a bw:Body ; hmas:exposesSignifier ex:cue .
                ex:cue bw:signifies ex:possibility .
                ex:possibility a bw:ObservableAffordance .
                ex:unrelated a bw:ObservableAffordance .
                """), null, "TURTLE");
        Map<String, Model> bodies = Map.of(uri, graph);
        String decision = "{\"body_uri\":\""+uri+"\",\"affordance_uri\":\""+affordance+
                "\",\"task\":\""+task+"\",\"reason\":\"Observed signifier\"}";
        require(OllamaTaskAdvisor.parseDecision(decision, bodies, task).proposed(), "valid proposal");
        for (String invalid : new String[]{
                decision.replace(uri, "urn:test:invented"),
                decision.replace(affordance, "urn:test:unrelated"),
                decision.replace(task, "unsupported_task"),
                "{}"}) {
            try {
                OllamaTaskAdvisor.parseDecision(invalid, bodies, task);
                throw new AssertionError("invalid proposal accepted");
            } catch (IllegalStateException expected) { }
        }
        require(!OllamaTaskAdvisor.parseDecision(
                "{\"body_uri\":\"\",\"affordance_uri\":\"\",\"task\":\"none\",\"reason\":\"Insufficient evidence\"}",
                bodies, task).proposed(), "abstention");

        // A deliberately mocked Ollama response tests transport and validation, not inference quality.
        AtomicReference<JsonObject> request = new AtomicReference<>();
        HttpServer server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        server.createContext("/api/chat", exchange -> {
            request.set(JsonParser.parseString(new String(exchange.getRequestBody().readAllBytes(),
                    StandardCharsets.UTF_8)).getAsJsonObject());
            JsonObject message = new JsonObject();
            message.addProperty("content", decision);
            JsonObject reply = new JsonObject();
            reply.add("message", message);
            reply.addProperty("done", true);
            reply.addProperty("done_reason", "stop");
            byte[] bytes = reply.toString().getBytes(StandardCharsets.UTF_8);
            exchange.sendResponseHeaders(200, bytes.length);
            exchange.getResponseBody().write(bytes);
            exchange.close();
        });
        server.start();
        try {
            JsonObject observation = new JsonObject();
            observation.addProperty("goal", "Test goal");
            observation.addProperty("workspace_rdf", "<urn:test:workspace> <urn:test:contains> <"+uri+"> .");
            var result = OllamaTaskAdvisor.advise("http://127.0.0.1:" + server.getAddress().getPort(),
                    "test-model", observation, bodies, task);
            require(result.proposed() && result.bodyUri().equals(uri), "mock protocol");
            String prompt = request.get().getAsJsonArray("messages").get(1).getAsJsonObject().get("content").getAsString();
            require(prompt.contains("ex:cue") && prompt.contains("workspace_rdf"), "observation RDF sent");
            require(!request.get().get("stream").getAsBoolean(), "nonstreaming JSON");
        } finally {
            server.stop(0);
        }
        System.out.println("PASS: local Ollama HTTP protocol (mock), evidence and proposal validation.");
    }

    private static void require(boolean condition, String explanation) {
        if (!condition) throw new AssertionError(explanation);
    }
}
