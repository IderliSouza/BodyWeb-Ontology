# JaCaMo + Yggdrasil — autonomous Jason agents (experimental branch)

## Start the entire scenario

```bash
cd experiments/jacamo-yggdrasil
docker compose up --build
```

The Compose deployment starts the **real Yggdrasil RDF server**, followed by
**four real Jason/JaCaMo agents**: Bob (supervisor), Charlie (fragile transport),
David (fast handling), and Alice (small parcels).

- The Yggdrasil Web body descriptions expose semantic abilities, QUDT
  carrying capacities, signifiers and advertised observable affordances.
- Each other agent has matching **Jason beliefs**, a startup `!ready` goal,
  and an achievement-goal plan that only prints a `CHECK` when requested.
- Bob discovers all three bodies via Yggdrasil HTTP + Jena SHACL, as before.
  Charlie alone fits a 15 kg fragile box whose intended destination is ZoneB.
- When Bob selects a collaborator, `agentForBody` reads the explicit
  `demo:jasonAgentName` RDF routing property and Bob sends the **Jason
  achievement message** `.send(Recipient, achieve, transport_fragile_goods(box01, zone_b))`.
- Charlie's Jason plan `+!transport_fragile_goods(Cargo, Destination)`
  prints a confirmation only. **No cargo moves, no external HTTP action
  runs, and no transport acceptance protocol exists yet.**
- David's `+!handle_goods_fast(Cargo)` and Alice's
  `+!handle_small_parcel(Cargo)` are ready to be activated by corresponding
  Jason `achieve` messages in later experiments. Bob does not send them
  requests in the current selection scenario.

**Expected console:** `BOB: found 3 body resource(s).`,
`BOB: candidate found: .../charlieBody`, `BOB: request sent to charlie...`,
and `CHARLIE: CHECK — goal transport_fragile_goods triggered...`.

The `demo:jasonAgentName` property is a **demo-specific transport binding**,
not a BodyWeb ontology axiom and not an automatic equivalence between a Web
body and an agent process. This experiment uses Jason's local messaging,
not Yggdrasil's message service.

## Inspect

```bash
docker compose logs -f bob
curl -H 'Accept: text/turtle' http://localhost:8080/workspaces/DockA
curl -H 'Accept: text/turtle' http://localhost:8080/workspaces/DockA/artifacts/charlieBody
docker compose down
```

See [Docker setup](docker/README.md) and
[the standalone SHACL navigation experiment](../shacl-navigation/).
