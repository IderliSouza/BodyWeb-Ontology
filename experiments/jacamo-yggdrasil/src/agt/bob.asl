// Bob's own goal: transport the cargo to ZoneB (not published on Charlie).
// Scenario-specific configuration and private task, not part of the Java client.
workspace_uri("http://localhost:8080/workspaces/DockA").
transport_task("http://localhost:8080/workspaces/DockA/artifacts/box01",
               "http://localhost:8080/workspaces/ZoneB", box01, zone_b).
transport_vocabulary("http://localhost:8080/workspaces/warehouse/artifacts/vocabulary#").
recipient_property("http://localhost:8080/workspaces/warehouse/artifacts/vocabulary#jasonAgentName").
expected_peers(2).

!find_collaborator.

+!find_collaborator
    <- .print("BOB: entering DockA; my goal is box01 at ZoneB.");
       publish(MyBody)[artifact_name(bobBody),wsp("local")];
       .print("BOB: BODY PUBLISHED at ", MyBody);
       !await_publications(MyBody).

+!await_publications(MyBody) : workspace_uri(Workspace)
    <- scanWorkspace(Workspace, MyBody, Number);
       !bodies_ready(MyBody, Number).

+!bodies_ready(MyBody, Number) : expected_peers(Minimum) & Number < Minimum
    <- .print("BOB: ", Number, " body resource(s) published; waiting for arrivals.");
       .wait(350);
       !await_publications(MyBody).

+!bodies_ready(MyBody, Number) : expected_peers(Minimum) & Number >= Minimum
    <- .print("BOB: found ", Number, " body resource(s).");
       !inspect(MyBody, 0, Number).

+!inspect(MyBody, Index, Number) : Index < Number & transport_task(Cargo, Destination, _, _) & transport_vocabulary(Vocabulary)
    <- bodyAt(MyBody, Index, BodyURI);
       assess(BodyURI, Cargo, Destination, Vocabulary,
              Context, Capacity, GoalMatch);
       .print("BOB: body=", BodyURI,
              " context=",Context," capacity=",Capacity,
              " postcondition_matches_goal=",GoalMatch);
       !consider(BodyURI, Context, Capacity, GoalMatch);
       Next = Index + 1;
       !inspect(MyBody, Next, Number).

+!inspect(MyBody, Index, Number) : Index >= Number
    <- .print("BOB: discovery and evaluation completed.").

+!consider(Body, true, true, true) : recipient_property(RecipientProperty) & transport_task(_, _, CargoName, DestinationName)
    <- +potential_collaborator(Body);
       .print("BOB: candidate found: ", Body,
              ". Sending a Jason achievement request; no transport executed.");
       agentForBody(Body, RecipientProperty, Recipient);
       .send(Recipient, achieve, transport_fragile_goods(CargoName, DestinationName));
       .print("BOB: request sent to ", Recipient, " for ", CargoName, " at ", DestinationName, ".").

+!consider(Body, Context, Capacity, GoalMatch) : (Context == false | Capacity == false | GoalMatch == false)
    <- .print("BOB: insufficient evidence for ", Body,
              ". Context=",Context," Capacity=",Capacity," GoalMatch=",GoalMatch).

{ include("$jacamo/templates/common-cartago.asl") }
