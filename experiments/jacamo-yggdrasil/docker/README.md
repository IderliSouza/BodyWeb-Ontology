# Docker — minimal SAMOD runtime

Run from the experiment folder:

```bash
docker compose down
docker compose up --build
```

Yggdrasil starts without bodies; then Bob, Charlie and David, as live
Jason agents, each own an individual CArtAgO `BodyArtifact` exposing a `bodyURI` and
publish their own RDF body resource. The separate shared `bodyWebClient` artifact
handles RDF discovery and assessment, not individual embodiment. Bob's supervisor
body is excluded from collaborator discovery. Bob evaluates Charlie and
David with the CArtAgO Java/Jena SHACL artifact. Only Charlie meets the
cargo context, payload capacity and destination-postcondition pattern;
he receives a Jason `achieve` message and logs CHECK (no transport).

Charlie and David both describe a 20 kg carrying capacity, as in the SAMOD example,
and box01 represents one 15 kg fragile shipment item. See the parent
README for the deliberate minimal subset of the SAMOD model.

Native Yggdrasil HTTP agent join is disabled; agents join JaCaMo and
publish RDF body descriptions to Yggdrasil by HTTP POST. The Docker image
applies `docker/bodyweb-yggdrasil.patch` to its pinned upstream revision.
Only `bw:Body` publications bypass the generic profile builder. Their RDF
is checked against the original agent-owned graph, and containment is
registered on the workspace with the body URI directly. JaCaMo shares Yggdrasil's
network namespace to resolve `localhost:8080` consistently.

For logs: `docker compose logs -f bob`.
For RDF: `curl -H 'Accept: text/turtle' http://localhost:8080/workspaces/DockA`.
Stop: `docker compose down`.

Without code changes, rebuild is unnecessary:
`docker compose down && docker compose up`.
