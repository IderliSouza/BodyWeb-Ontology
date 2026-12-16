// Bob is the observing agent. His own goal is private, not part of another body.
// Scenario-specific configuration and private task, not part of the Java client.
workspace_uri("http://localhost:8080/workspaces/DockA").
transport_task("http://localhost:8080/workspaces/DockA/artifacts/box01",
               "http://localhost:8080/workspaces/ZoneB", box01, zone_b).
// Bind the body and Thing of the current task to the RDF assessment roles.
assessment_roles("http://localhost:8080/workspaces/warehouse/artifacts/vocabulary#executor",
                 "http://localhost:8080/workspaces/warehouse/artifacts/vocabulary#cargo",
                 "http://localhost:8080/workspaces/warehouse/artifacts/vocabulary#destination").
goal_path("http://localhost:8080/workspaces/warehouse/artifacts/vocabulary#currentWorkspace").
recipient_property("http://localhost:8080/workspaces/warehouse/artifacts/vocabulary#jasonAgentName").
expected_peers(2).

!find_collaborator.

+!find_collaborator
    <- .print("BOB: entering DockA; my goal is box01 at ZoneB.");
       publishBody(ObserverBodyURI)[artifact_name(bobBody),wsp("local")];
       .print("BOB: BODY PUBLISHED at ", ObserverBodyURI);
       !await_publications(ObserverBodyURI).

+!await_publications(ObserverBodyURI) : workspace_uri(Workspace)
    <- discoverBodiesInWorkspace(Workspace, ObserverBodyURI, Number);
       !bodies_ready(ObserverBodyURI, Number).

+!bodies_ready(ObserverBodyURI, Number) : expected_peers(Minimum) & Number < Minimum
    <- .print("BOB: ", Number, " body resource(s) published; waiting for arrivals.");
       .wait(350);
       !await_publications(ObserverBodyURI).

+!bodies_ready(ObserverBodyURI, Number) : expected_peers(Minimum) & Number >= Minimum
    <- .print("BOB: found ", Number, " body resource(s).");
       !observe_body(ObserverBodyURI, 0, Number).

+!observe_body(ObserverBodyURI, Index, Number) : Index < Number & transport_task(Cargo, Destination, _, _) & assessment_roles(BodyRole, ThingRole, DestinationRole) & goal_path(GoalPath)
    <- discoveredBodyAt(ObserverBodyURI, Index, ObservableAgentBodyURI);
       assessObservableAffordances(ObservableAgentBodyURI, Cargo, Destination,
              BodyRole, ThingRole, DestinationRole, GoalPath,
              RecommendedContextMatches, PreconditionsSatisfied, DestinationPostconditionPatternMatchesGoal);
       .print("BOB: body=", ObservableAgentBodyURI,
              " recommended_context_matches=",RecommendedContextMatches," preconditions_satisfied=",PreconditionsSatisfied,
              " destination_postcondition_pattern_matches_goal=",DestinationPostconditionPatternMatchesGoal);
       !consider_collaboration(ObservableAgentBodyURI, RecommendedContextMatches, PreconditionsSatisfied, DestinationPostconditionPatternMatchesGoal);
       Next = Index + 1;
       !observe_body(ObserverBodyURI, Next, Number).

+!observe_body(ObserverBodyURI, Index, Number) : Index >= Number
    <- .print("BOB: discovery and evaluation completed.").

+!consider_collaboration(ObservableAgentBodyURI, true, true, true) : recipient_property(RecipientProperty) & transport_task(_, _, CargoName, DestinationName)
    <- +potential_collaborator(ObservableAgentBodyURI);
       .print("BOB: candidate found: ", ObservableAgentBodyURI,
              ". Sending a Jason achievement request; transport is not directly invoked.");
       resolveJasonRecipientForBody(ObservableAgentBodyURI, RecipientProperty, Recipient);
       .send(Recipient, achieve, transport_fragile_goods(CargoName, DestinationName));
       .print("BOB: request sent to ", Recipient, " for ", CargoName, " at ", DestinationName, ".").

+!consider_collaboration(ObservableAgentBodyURI, RecommendedContextMatches, PreconditionsSatisfied, DestinationPostconditionPatternMatchesGoal) : (RecommendedContextMatches == false | PreconditionsSatisfied == false | DestinationPostconditionPatternMatchesGoal == false)
    <- .print("BOB: insufficient evidence for ", ObservableAgentBodyURI,
              ". recommended_context_matches=",RecommendedContextMatches,
              " preconditions_satisfied=",PreconditionsSatisfied,
              " destination_postcondition_pattern_matches_goal=",DestinationPostconditionPatternMatchesGoal).

{ include("$jacamo/templates/common-cartago.asl") }
