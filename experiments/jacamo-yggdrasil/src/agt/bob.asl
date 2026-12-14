// Bob's own goal: transport the cargo to ZoneB (not published on Charlie).
!find_collaborator.

+!find_collaborator
    <- .print("BOB: entering DockA; my goal is box01 at ZoneB.");
       scanWorkspace("http://localhost:8080/workspaces/DockA", Number);
       .print("BOB: found ", Number, " body resource(s).");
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
              ". No task accepted or executed.").

+!consider(Body, Context, Capacity, GoalMatch)
    <- .print("BOB: insufficient evidence for ", Body,
              ". Context=",Context," Capacity=",Capacity," GoalMatch=",GoalMatch).

{ include("$jacamo/templates/common-cartago.asl") }
