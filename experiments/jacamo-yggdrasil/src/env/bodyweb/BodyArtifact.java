package bodyweb;

import cartago.Artifact;
import cartago.OPERATION;
import cartago.OpFeedbackParam;

/**
 * An individual JaCaMo body with a discoverable Web identity.
 *
 * The CArtAgO artifact exposes only the URI. Abilities, location, signifiers,
 * pre/postconditions and affordances live in the linked BodyWeb RDF document;
 * they are deliberately not duplicated as Java fields.
 *
 * Agents observe the bodyURI property after focusing on the artifact. Other
 * JaCaMo agents can also focus on this artifact and dereference the same URI.
 */
public class BodyArtifact extends Artifact {

    private String bodyURI;

    void init(String owner) {
        bodyURI = BodyWebClientArtifact.bodyUriFor(owner);
        defineObsProperty("bodyURI", bodyURI);
    }

    /** Publish the RDF document of THIS body's owner, not an arbitrary agent. */
    @OPERATION
    public void publish(OpFeedbackParam<String> publishedURI) {
        BodyWebClientArtifact.publishOwnedBody(bodyURI);
        publishedURI.set(bodyURI);
    }
}
