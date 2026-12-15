// Bob's own goal: transport the cargo to ZoneB (not published on Charlie).
!find_collaborator.

+!find_collaborator
    <- .print("BOB: entering DockA; my goal is box01 at ZoneB.");
       publish(MyBody)[artifact_name(bobBody)];
       .print("BOB: BODY PUBLISHED at ", MyBody);
       !await_publications.

+!await_publications
    <- scanWorkspace("http://localhost:8080/workspaces/DockA", "bob", Number);
       !bodies_ready(Number).

+!bodies_ready(Number) : Number < 2
    <- .print("BOB: ", Number, " body resource(s) published; waiting for arrivals.");
       .wait(350);
       !await_publications.

+!bodies_ready(Number) : Number >= 2
    <- .print("BOB: found ", Number, " body resource(s).");
       !inspect(0, Number).

+!inspect(Index, Number) : Index < Number
    <- bodyAt(Index, BodyURI);
       assess(BodyURI,
              "http://localhost:8080/workspaces/DockA/artifacts/box01",
              "http://localhost:8080/workspaces/ZoneB",
              Context, Capacity, GoalMatch);
       .print("BOB: body=", BodyURI,
              " context=",Context," capacity=",Capacity,
              " postcondition_matches_goal=",GoalMatch);
       !consider(BodyURI, Context, Capacity, GoalMatch);
       Next = Index + 1;
       !inspect(Next, Number).

+!inspect(Index, Number) : Index >= Number
    <- .print("BOB: discovery and evaluation completed.").

+!consider(Body, true, true, true)
    <- +potential_collaborator(Body);
       .print("BOB: candidate found: ", Body,
              ". Sending a Jason achievement request; no transport executed.");
       agentForBody(Body, Recipient);
       .send(Recipient, achieve, transport_fragile_goods(box01, zone_b));
       .print("BOB: request sent to ", Recipient, " for box01 at zone_b.").

+!consider(Body, Context, Capacity, GoalMatch)
    <- .print("BOB: insufficient evidence for ", Body,
              ". Context=",Context," Capacity=",Capacity," GoalMatch=",GoalMatch).

{ include("$jacamo/templates/common-cartago.asl") }
