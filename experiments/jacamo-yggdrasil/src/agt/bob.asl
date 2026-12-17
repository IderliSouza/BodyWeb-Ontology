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
// Agent's own objective; permitted Jason request is explicit, not model-generated code.
llm_goal("Transport the fragile goods identified by the Thing URI to the destination URI without damage.").
permitted_task("transport_fragile_goods").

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
       !ask_llm(ObserverBodyURI).

+!ask_llm(ObserverBodyURI) : workspace_uri(Workspace) & transport_task(Cargo, Destination, _, _) & llm_goal(Goal) & permitted_task(AllowedTask)
    <- .print("BOB: reading live RDF and asking the local LLM for a collaboration proposal.");
       proposeTask(Workspace, ObserverBodyURI, Cargo, Destination, Goal, AllowedTask,
                   Proposed, BodyURI, AffordanceURI, Task, Reason)[artifact_name(llmReasoner),wsp("local")];
       .print("BOB: LLM proposal=", Proposed, " body=", BodyURI, " affordance=", AffordanceURI,
              " task=", Task, " reason=", Reason);
       !consider_proposal(Proposed, BodyURI, AffordanceURI, Task).

+!consider_proposal(false, _, _, _)
    <- .print("BOB: no LLM-supported task proposal; no request sent.").

+!consider_proposal(true, BodyURI, AffordanceURI, Task) : permitted_task(Task) & transport_task(Cargo, Destination, _, _) & assessment_roles(BodyRole, ThingRole, DestinationRole) & goal_path(GoalPath)
    <- verifyProposedAffordance(BodyURI, AffordanceURI, Cargo, Destination,
                                BodyRole, ThingRole, DestinationRole, GoalPath, Supported);
       .print("BOB: symbolic verification of LLM proposal=", Supported);
       !request_if_supported(Supported, BodyURI, Task).

+!request_if_supported(true, BodyURI, "transport_fragile_goods") : recipient_property(RecipientProperty) & transport_task(_, _, CargoName, DestinationName)
    <- +potential_collaborator(BodyURI);
       resolveJasonRecipientForBody(BodyURI, RecipientProperty, Recipient);
       .send(Recipient, achieve, transport_fragile_goods(CargoName, DestinationName));
       .print("BOB: LLM task request sent to ", Recipient, " for ", CargoName, " at ", DestinationName, ".").

+!request_if_supported(false, _, _)
    <- .print("BOB: insufficient symbolic evidence; no request sent.").

{ include("$jacamo/templates/common-cartago.asl") }
