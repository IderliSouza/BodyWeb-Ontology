# Docker Compose — agent-owned body publication

```bash
cd experiments/jacamo-yggdrasil
docker compose down
docker compose up --build --force-recreate
```

Yggdrasil is compiled from upstream's pinned version, with no agent body RDF
descriptions preloaded into the server. Its `DockA` contains only `box01`
at startup. JaCaMo starts Bob, Charlie, David and Alice. Each other Jason
agent focuses the shared CArtAgO `discovery` artifact on entering the
`local` JaCaMo workspace, then calls `publishBody` to POST its own RDF
body to `http://localhost:8080/workspaces/DockA/artifacts/`.

**Important:** Yggdrasil's native HTTP `join` API is not enabled in the
static environment configuration used here. The join is into JaCaMo, and
Yggdrasil hosts the **dynamically registered RDF body artifacts**.

Bob waits for three published bodies before evaluating them:
Charlie has 20 kg capacity, fragile context and matching goal;
David has 30 kg and fast-handling but mismatched goal;
Alice has 10 kg and small-parcel context. Only Charlie receives a
Jason `achieve` message and prints `CHARLIE: CHECK`.

Inspect with `docker compose logs -f bob`, and query Yggdrasil:
`curl -H 'Accept: text/turtle' http://localhost:8080/workspaces/DockA`.
Stop with `docker compose down`.

The Docker runtime uses Java 21 and explicit headless Java logging. The
agent and Yggdrasil services share a network namespace so they can both
use canonical `http://localhost:8080` RDF IRIs. Port 8080 is published only
on the host loopback interface. The server stores its RDF in memory for
this experiment, so `docker compose down` followed by a fresh deployment
returns DockA to its empty-body starting state.
