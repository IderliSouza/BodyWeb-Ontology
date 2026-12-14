// Alice handles light, small parcels; box01 (15 kg) is unsuitable.
body_uri("http://localhost:8080/workspaces/DockA/artifacts/aliceBody").
ability(small_parcel_handling).
capacity_kg(10).
signifier(small_parcel).
observable_affordance(handle_small_parcel).

!ready.

+!ready
    <- publishBody("alice", BodyURI);
       .print("ALICE: BODY PUBLISHED at ", BodyURI);
       .print("ALICE: READY — small parcel handling; capacity=10 kg.").

// Triggered only if another Jason agent sends an achieve request for this goal.
+!handle_small_parcel(Cargo)
    <- .print("ALICE: CHECK — goal handle_small_parcel triggered; cargo=",
              Cargo, ". No task executed.").

{ include("$jacamo/templates/common-cartago.asl") }
