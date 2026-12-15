package bodyweb;

import cartago.Artifact;
import cartago.OPERATION;
import cartago.OpFeedbackParam;
import java.io.InputStream;
import java.io.IOException;
import java.nio.charset.StandardCharsets;

/**
 * An individual JaCaMo body with a configured, discoverable Web identity.
 * Only bodyURI is observable; semantics live in the RDF description.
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
    public void publish(OpFeedbackParam<String> publishedURI) {
        try (InputStream input = BodyArtifact.class.getResourceAsStream(rdfResource)) {
            if (input == null) {
                throw new IllegalStateException("Missing body RDF resource: " + rdfResource);
            }
            String turtle = new String(input.readAllBytes(), StandardCharsets.UTF_8);
            BodyWebClientArtifact.publishOwnedBody(address, publisherWebId, turtle);
            publishedURI.set(address.bodyUri());
        } catch (IOException e) {
            throw new IllegalStateException("Could not read body RDF: " + rdfResource, e);
        }
    }
}
