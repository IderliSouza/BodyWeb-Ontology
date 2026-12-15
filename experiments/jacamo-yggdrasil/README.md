# Minimal executable SAMOD warehouse — JaCaMo + Yggdrasil

**Experimental branch:** `experiment/jacamo-yggdrasil` (not `main`).

This branch runs the same **three agents** named in the SAMOD warehouse
scenarios: **Bob** (logistics supervisor), **Charlie** (fragile transport),
and **David** (fast transport). Alice has been removed. This is a deliberately
**minimal executable subset**, not a full implementation of all SAMOD shapes,
routes or interactions.

## Run

```bash
git switch experiment/jacamo-yggdrasil
git pull origin experiment/jacamo-yggdrasil
cd experiments/jacamo-yggdrasil
docker compose down
docker compose up --build
```

Later runs without code changes: `docker compose down && docker compose up`.

## Scenario

DockA starts with only `box01`, representing **one 15 kg fragile shipment
item** from the five-box SAMOD scenario. ZoneB is Bob's intended destination.
The bodies are **not preloaded** into Yggdrasil.

On JaCaMo workspace entry, all three agents POST agent-owned Turtle bodies
(`bobBody`, `charlieBody`, `davidBody`) to Yggdrasil. Bob's own body
exposes `LogisticSupervisionAbility`; it is excluded from collaborator
discovery. Bob waits to discover **two other bodies** and evaluates both.

| Agent | SAMOD-inspired abilities | BodyWeb signifier | SHACL context | SHACL capacity | Goal pattern | Bob |
| --- | --- | --- | --- | --- | --- | --- |
| Bob | LogisticSupervisionAbility | No candidate signifier | n/a | n/a | n/a | Observer, excluded |
| Charlie | TransportUpTo20kg, GripperPressureControl, TransportSpeedControl | FragileTransportSignifier | true | 15 ≤ 20 kg | true | **Selected** |
| David | TransportUpTo20kg, FastRoutePlanning, CarryingAbility | FastTransportSignifier | true | 15 ≤ 20 kg | false | Rejected |

The CArtAgO Java artifact navigates real HTTP RDF in Yggdrasil and uses
**Apache Jena SHACL** to validate relevant context and mass/capacity. With
several abilities in each body, the evaluator specifically finds the one
that publishes `demo:payloadCapacity`, rather than relying on arbitrary
RDF statement order. The postcondition/goal result still **recognizes a
SHACL equality pattern**, not a guaranteed effect or an executed action.

Only `TransportFragileGoods` is represented for Charlie, with
`LoadWithinCarryingCapacity`, `GoodsTransferredBetweenWorkspaces`,
and `GoodsRemainUndamaged`. The SAMOD cooperative affordance and the
route, reachability and priority constraints are intentionally left out:
there is no measured world state for validating them.

Bob sends `.send(charlie, achieve, transport_fragile_goods(box01, zone_b))`.
Charlie's Jason plan logs `CHARLIE: CHECK`. **No cargo actually moves.**

## Expected logs

```text
[bob] BOB: BODY PUBLISHED at .../bobBody
[charlie] CHARLIE: BODY PUBLISHED at .../charlieBody
[david] DAVID: BODY PUBLISHED at .../davidBody
[bob] BOB: found 2 body resource(s).
[bob] BOB: body=.../charlieBody context=true capacity=true postcondition_matches_goal=true
[bob] BOB: body=.../davidBody context=true capacity=true postcondition_matches_goal=false
[bob] BOB: request sent to charlie for box01 at zone_b.
[charlie] CHARLIE: CHECK — goal transport_fragile_goods triggered
[bob] BOB: discovery and evaluation completed.
```

Body discovery order is not guaranteed. Initial HTTP 404 responses from
Yggdrasil are expected when each agent checks whether its body URI exists.

## Boundaries

Agents join the **JaCaMo local** workspace. Yggdrasil's native `join`
endpoint is disabled; the body artifacts are registered independently using
Yggdrasil's HTTP POST API. Bob waits for two peer bodies in this controlled
example; discovery is not yet a general event-driven algorithm.

The static `examples/warehouse.ttl` plus SAMOD competency-question
tests remain unchanged; this executable instance uses localhost IRIs
and only the evidence needed to demonstrate body publication, RDF
discovery, SHACL context/capacity and Jason goal activation.

[Docker notes](docker/README.md)
