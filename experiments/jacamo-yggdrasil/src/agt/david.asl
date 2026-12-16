// The CArtAgO davidBody artifact holds the URI to David's RDF body.
// BodyWeb semantics are obtained by dereferencing that URI, not by
// mirroring abilities, signifiers or signaled interaction possibilities in Jason beliefs.
!ready.

+!ready
    <- publishBody(BodyURI)[artifact_name(davidBody),wsp("local")];
       .print("DAVID: BODY PUBLISHED at ", BodyURI);
       .print("DAVID: READY — body description available for observation.").

// Triggered only if another Jason agent sends an achieve request for this goal.
+!fast_transport(Cargo)
    <- .print("DAVID: CHECK — goal fast_transport triggered; cargo=",
              Cargo, ". No task executed.").

{ include("$jacamo/templates/common-cartago.asl") }
