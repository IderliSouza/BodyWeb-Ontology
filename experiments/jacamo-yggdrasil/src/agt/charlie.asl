// Charlie's BDI beliefs mirror his published BodyWeb body.
// Being requested does not mean transport has been executed.
body_uri("http://localhost:8080/workspaces/DockA/artifacts/charlieBody").
ability(transport_up_to_20kg).
ability(gripper_pressure_control).
ability(transport_speed_control).
capacity_kg(20).
signifier(fragile_transport_signifier).
observable_affordance(transport_fragile_goods).

!ready.

+!ready
    <- publishBody("charlie", BodyURI);
       .print("CHARLIE: BODY PUBLISHED at ", BodyURI);
       .print("CHARLIE: READY — fragile transport; capacity=20 kg.").

// Jason achievement message: .send(charlie, achieve, transport_fragile_goods(...))
// In this iteration the plan deliberately only records activation.
+!transport_fragile_goods(Cargo, Destination)
    <- .print("CHARLIE: CHECK — goal transport_fragile_goods triggered; cargo=",
              Cargo, " destination=", Destination,
              ". No task executed.").

{ include("$jacamo/templates/common-cartago.asl") }
