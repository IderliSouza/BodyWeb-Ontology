// The CArtAgO charlieBody artifact holds the URI to Charlie's RDF body.
// Abilities, signifiers and the interaction possibilities they signal are described in RDF.
// The signifier signals a possibility of interaction with the environment.
// An achievement request is not direct invocation or realization of that observable affordance.
!ready.

+!ready
    <- publishBody(BodyURI)[artifact_name(charlieBody),wsp("local")];
       .print("CHARLIE: BODY PUBLISHED at ", BodyURI);
       .print("CHARLIE: READY — body description available for observation.").

// Jason achievement message: .send(charlie, achieve, transport_fragile_goods(...))
// In this iteration the plan deliberately only records activation.
+!transport_fragile_goods(Cargo, Destination)
    <- .print("CHARLIE: CHECK — goal transport_fragile_goods triggered; cargo=",
              Cargo, " destination=", Destination,
              ". No task executed.").

{ include("$jacamo/templates/common-cartago.asl") }
