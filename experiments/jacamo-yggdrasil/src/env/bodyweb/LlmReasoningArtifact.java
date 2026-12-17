package bodyweb;

import cartago.Artifact;
import cartago.OPERATION;
import cartago.OpFeedbackParam;
import org.apache.jena.rdf.model.*;
import org.apache.jena.vocabulary.RDF;
import com.google.gson.*;
import java.io.StringWriter;
import java.util.LinkedHashMap;
import java.util.Map;
import static bodyweb.BodyWebClientArtifact.*;

/** The observing agent uses a local LLM to propose a task from live Web evidence. */
public class LlmReasoningArtifact extends Artifact {
    static final String NO_TASK = "none";

    @OPERATION
    public void proposeTask(String workspaceUri, String observerBodyUri, String thingUri,
                            String destinationUri, String goal, String allowedTask,
                            OpFeedbackParam<Boolean> proposed, OpFeedbackParam<String> bodyUri,
                            OpFeedbackParam<String> affordanceUri, OpFeedbackParam<String> task,
                            OpFeedbackParam<String> reason) {
        try {
            Map<String, Model> candidates = new LinkedHashMap<>();
            for (String uri : discoverBodies(workspaceUri, observerBodyUri)) {
                candidates.put(uri, retrieveRdf(uri));
            }
            JsonObject observation = new JsonObject();
            observation.addProperty("goal", goal);
            observation.addProperty("thing_uri", thingUri);
            observation.addProperty("destination_uri", destinationUri);
            observation.addProperty("workspace_uri", workspaceUri);
            observation.addProperty("workspace_rdf", turtle(retrieveRdf(workspaceUri)));
            observation.addProperty("thing_rdf", turtle(retrieveRdf(thingUri)));
            observation.addProperty("destination_rdf", turtle(retrieveRdf(destinationUri)));
            observation.addProperty("observer_body_rdf", turtle(retrieveRdf(observerBodyUri)));
            var decision = OllamaTaskAdvisor.advise(
                    System.getenv().getOrDefault("BODYWEB_OLLAMA_URL", "http://ollama:11434"),
                    System.getenv().getOrDefault("BODYWEB_LLM_MODEL", "qwen2.5:7b"),
                    observation, candidates, allowedTask);
            proposed.set(decision.proposed());
            bodyUri.set(decision.bodyUri());
            affordanceUri.set(decision.affordanceUri());
            task.set(decision.task());
            reason.set(decision.reason());
        } catch (Exception e) {
            if (e instanceof InterruptedException) Thread.currentThread().interrupt();
            // No rule-based fallback or simulated inference: no request on model failure.
            proposed.set(false);
            bodyUri.set("");
            affordanceUri.set("");
            task.set(NO_TASK);
            reason.set("LLM proposal unavailable: " + e.getClass().getSimpleName());
        }
    }

    static String turtle(Model graph) {
        StringWriter out = new StringWriter();
        graph.write(out, "TURTLE");
        return out.toString();
    }

    /** Only actual, explicitly typed observable affordances signaled by this body are eligible. */
    static boolean signals(Model graph, String bodyUri, String affordanceUri) {
        if (affordanceUri.isBlank()) return false;
        Resource body = graph.createResource(bodyUri);
        Resource affordance = graph.createResource(affordanceUri);
        return graph.contains(affordance, RDF.type, graph.createResource(BW + "ObservableAffordance"))
                && graph.listObjectsOfProperty(body, p(HMAS + "exposesSignifier")).toList().stream()
                   .filter(RDFNode::isResource)
                   .anyMatch(node -> graph.contains(node.asResource(), p(BW + "signifies"), affordance));
    }
}
