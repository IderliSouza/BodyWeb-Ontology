// David advertises fast handling, not a destination guarantee.
body_uri("http://localhost:8080/workspaces/DockA/artifacts/davidBody").
ability(fast_cargo_handling).
capacity_kg(30).
signifier(fast_handling).
observable_affordance(handle_goods_fast).

!ready.

+!ready
    <- publishBody("david", BodyURI);
       .print("DAVID: BODY PUBLISHED at ", BodyURI);
       .print("DAVID: READY — fast cargo handling; capacity=30 kg.").

// Triggered only if another Jason agent sends an achieve request for this goal.
+!handle_goods_fast(Cargo)
    <- .print("DAVID: CHECK — goal handle_goods_fast triggered; cargo=",
              Cargo, ". No task executed.").

{ include("$jacamo/templates/common-cartago.asl") }
