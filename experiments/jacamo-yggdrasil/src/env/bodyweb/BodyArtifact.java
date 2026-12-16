package bodyweb;

import cartago.Artifact;
import cartago.OPERATION;
import cartago.OpFeedbackParam;
import java.io.InputStream;
import java.io.IOException;
import java.nio.charset.StandardCharsets;

/**
 * A CArtAgO artifact linking an individual agent to its discoverable bw:Body resource.
 * Only the bodyURI property is observable here; abilities, signifiers and
 * signaled interaction possibilities are described in the body RDF.
 */
public class BodyArtifact extends Artifact {
    private BodyAddress address;
    private String rdfResource;
    private String publisherWebId;

    void init(String workspaceUri, String slug, String rdfResource, String publisherWebId) {
        this.address = new BodyAddress(workspaceUri, slug);
        this.rdfResource = rdfResource;
        this.publisherWebId = publisherWebId;
        defineObsProperty("bodyURI", address.bodyUri());
    }

    @OPERATION
    public void publishBody(OpFeedbackParam<String> publishedBodyUri) {
        try (InputStream input = BodyArtifact.class.getResourceAsStream(rdfResource)) {
            if (input == null) {
                throw new IllegalStateException("Missing body RDF resource: " + rdfResource);
            }
            String turtle = new String(input.readAllBytes(), StandardCharsets.UTF_8);
            BodyWebClientArtifact.publishBodyDescription(address, publisherWebId, turtle);
            publishedBodyUri.set(address.bodyUri());
        } catch (IOException e) {
            throw new IllegalStateException("Could not read body RDF: " + rdfResource, e);
        }
    }
}
