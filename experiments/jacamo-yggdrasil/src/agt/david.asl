// David advertises fast handling, not a destination guarantee.
body_uri("http://localhost:8080/workspaces/DockA/artifacts/davidBody").
ability(transport_up_to_20kg).
ability(fast_route_planning).
ability(carrying).
capacity_kg(20).
signifier(fast_transport_signifier).
observable_affordance(fast_transport).

!ready.

+!ready
    <- publishBody("david", BodyURI);
       .print("DAVID: BODY PUBLISHED at ", BodyURI);
       .print("DAVID: READY — fast transport; capacity=20 kg.").

// Triggered only if another Jason agent sends an achieve request for this goal.
+!fast_transport(Cargo)
    <- .print("DAVID: CHECK — goal fast_transport triggered; cargo=",
              Cargo, ". No task executed.").

{ include("$jacamo/templates/common-cartago.asl") }
