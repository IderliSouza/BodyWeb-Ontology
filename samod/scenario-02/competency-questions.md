# Competency questions

| ID | Question | Expected answer |
|---|---|---|
| Q1 | Which agents does Bob identify in the warehouse? | `ex:charlie`; `ex:david` |
| Q2 | What can each observed agent do? | `ex:charlie`, `ex:TransportUpTo20kg`; `ex:charlie`, `ex:GripperPressureControl`; `ex:charlie`, `ex:TransportSpeedControl`; `ex:david`, `ex:TransportUpTo20kg`; `ex:david`, `ex:FastRoutePlanning`; `ex:david`, `ex:CarryingAbility` |
| Q3 | What possibilities for action does each agent announce to the other warehouse agents? | `ex:charlie`, `ex:FragileTransportSignifier`; `ex:david`, `ex:FastTransportSignifier` |
| Q4 | Which abilities are desirable for agents interested in the fragile goods transport operations announced by Charlie? | `ex:LogisticSupervisionAbility`; `ex:CarryingAbility` |
| Q5 | In which situations are these operations relevant? | `ex:FragileBoxesAwaitingTransportAtDockA` |
| Q6 | How can other agents participate in fragile goods transport with Charlie? | `ex:RequestFragileTransport`; `ex:JointFragileTransport` |
| Q7 | What conditions does Charlie establish for accepting and performing fragile goods transport? | `ex:BoxesWeightAtMost20kg`; `ex:BoxesWithinCharlieGripperReach`; `ex:RouteFromDockAToZoneBAvailable`; `ex:CharlieHasNoConflictingPriorityTask`; `ex:AnotherAgentAgreesToAssistCharlie` |
| Q8 | What situations are expected after completion of the fragile goods transport operations? | `ex:FragileTransportCompleted`; `ex:JointFragileTransportCompleted`; `ex:FiveElectronicComponentBoxesStoredUndamagedAtZoneB` |
| Q9 | How can Bob cooperate with Charlie to transport fragile goods to the storage area? | `ex:RequestFragileTransport` |
