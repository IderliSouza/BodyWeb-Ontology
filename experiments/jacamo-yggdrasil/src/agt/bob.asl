// Bob is the observing agent. His own goal is private, not part of another body.
// Scenario-specific configuration and private task, not part of the Java client.
workspace_uri("http://localhost:8080/workspaces/DockA").
transport_task("http://localhost:8080/workspaces/DockA/artifacts/box01",
               "http://localhost:8080/workspaces/ZoneB", box01, zone_b).
transport_vocabulary("http://localhost:8080/workspaces/warehouse/artifacts/vocabulary#").
recipient_property("http://localhost:8080/workspaces/warehouse/artifacts/vocabulary#jasonAgentName").
discovery_interval_ms(1000).

!find_collaborator.

+!find_collaborator
    <- .print("BOB: entering DockA; my goal is box01 at ZoneB.");
       publishBody(ObserverBodyURI)[artifact_name(bobBody),wsp("local")];
       .print("BOB: BODY PUBLISHED at ", ObserverBodyURI);
       !search_until_found(ObserverBodyURI).

// Poll the live Web workspace until a body passes the transport assessment.
// No fixed peer count or discovery deadline is required.
+!search_until_found(ObserverBodyURI) : workspace_uri(Workspace) & not potential_collaborator(_)
    <- discoverBodiesInWorkspace(Workspace, ObserverBodyURI, Number);
       .print("BOB: discovered ", Number, " peer body resource(s) in this scan.");
       !observe_body(ObserverBodyURI, 0, Number);
       !continue_discovery(ObserverBodyURI).

+!continue_discovery(_) : potential_collaborator(_)
    <- .print("BOB: suitable collaborator found; stopping discovery.").

+!continue_discovery(ObserverBodyURI) : not potential_collaborator(_) & discovery_interval_ms(Interval)
    <- .print("BOB: no suitable collaborator yet; searching again.");
       .wait(Interval);
       !search_until_found(ObserverBodyURI).

+!observe_body(ObserverBodyURI, Index, Number) : Index < Number & not potential_collaborator(_) & transport_task(Cargo, Destination, _, _) & transport_vocabulary(Vocabulary)
    <- discoveredBodyAt(ObserverBodyURI, Index, ObservableAgentBodyURI);
       assessObservableTransportAffordances(ObservableAgentBodyURI, Cargo, Destination, Vocabulary,
              RecommendedContextMatches, CapacityPreconditionSatisfied, DestinationPostconditionPatternMatchesGoal, GripperReachPreconditionSatisfied);
       .print("BOB: body=", ObservableAgentBodyURI,
              " recommended_context_matches=",RecommendedContextMatches," capacity_precondition_satisfied=",CapacityPreconditionSatisfied,
              " destination_postcondition_pattern_matches_goal=",DestinationPostconditionPatternMatchesGoal,
              " gripper_reach_precondition_satisfied=",GripperReachPreconditionSatisfied);
       !consider_collaboration(ObservableAgentBodyURI, RecommendedContextMatches, CapacityPreconditionSatisfied,
              DestinationPostconditionPatternMatchesGoal, GripperReachPreconditionSatisfied);
       Next = Index + 1;
       !observe_body(ObserverBodyURI, Next, Number).

+!observe_body(_, Index, Number) : Index < Number & potential_collaborator(_)
    <- .print("BOB: a suitable collaborator was found; skipping remaining bodies.").

+!observe_body(_, Index, Number) : Index >= Number
    <- .print("BOB: current discovery scan completed.").

+!consider_collaboration(ObservableAgentBodyURI, true, true, true, true) : recipient_property(RecipientProperty) & transport_task(_, _, CargoName, DestinationName)
    <- +potential_collaborator(ObservableAgentBodyURI);
       .print("BOB: candidate found: ", ObservableAgentBodyURI,
              ". Sending a Jason achievement request; transport is not directly invoked.");
       resolveJasonRecipientForBody(ObservableAgentBodyURI, RecipientProperty, Recipient);
       .send(Recipient, achieve, transport_fragile_goods(CargoName, DestinationName));
       .print("BOB: request sent to ", Recipient, " for ", CargoName, " at ", DestinationName, ".").

+!consider_collaboration(ObservableAgentBodyURI, RecommendedContextMatches, CapacityPreconditionSatisfied, DestinationPostconditionPatternMatchesGoal, GripperReachPreconditionSatisfied) : (RecommendedContextMatches == false | CapacityPreconditionSatisfied == false | DestinationPostconditionPatternMatchesGoal == false | GripperReachPreconditionSatisfied == false)
    <- .print("BOB: insufficient evidence for ", ObservableAgentBodyURI,
              ". recommended_context_matches=",RecommendedContextMatches,
              " capacity_precondition_satisfied=",CapacityPreconditionSatisfied,
              " destination_postcondition_pattern_matches_goal=",DestinationPostconditionPatternMatchesGoal,
              " gripper_reach_precondition_satisfied=",GripperReachPreconditionSatisfied).

{ include("$jacamo/templates/common-cartago.asl") }
