# Fully containerized JaCaMo + Yggdrasil + BodyWeb

From the repository root:

```bash
cd experiments/jacamo-yggdrasil
docker compose up --build
```

This builds the **real upstream Yggdrasil JAR** in a Java 21 builder and the
**real JaCaMo + CArtAgO + Jena client** in a Gradle/Java 21 builder. It stages
all checked-in RDF descriptions and SHACL shapes in a container configuration.
No host Java, Gradle, Python virtualenv, manually cloned Yggdrasil, or prebuilt
JAR is required. Internet access is needed for the initial image build and
dependency downloads. Subsequent builds reuse Docker's layer caches.

Yggdrasil exposes its HTTP resources on **http://localhost:8080/**.
Bob uses the same `bob.asl`, `main.jcm`, and Java artifact as the manually
executed scenario: **no code or semantic data substitution** occurs. Bob shares
Yggdrasil's **network namespace** (`network_mode: service:yggdrasil`) so that
the existing `localhost:8080` IRIs resolve to the real server inside Docker.
The namespace is shared only by these two local experiment services; Bob does
not have its own port mappings. This is intentionally a small proof-of-concept
deployment, not an isolated production networking pattern.

```bash
docker compose ps
docker compose logs -f bob
docker compose logs -f yggdrasil
curl -H "Accept: text/turtle" http://localhost:8080/workspaces/DockA
docker compose down
```

Expected Bob log:
- 3 bodies discovered
- Charlie: context=true, capacity=true, goalMatch=true
- David: context=true, capacity=true, goalMatch=false
- Alice: context=false, capacity=false, goalMatch=false
- only Charlie registered as candidate.

Order is nondeterministic. Bob remains running as a Jason agent after finishing
the initial discovery. `docker compose down` stops both containers.

**Port 8080 must be free**. If the manually started Yggdrasil is still running,
stop it with Ctrl+C before `docker compose up --build`.

Security: port 8080 is published only on the host's loopback interface.
No other agent/CArtAgO ports are forwarded to the host.

To rebuild from scratch:
`docker compose build --no-cache` (slow; rebuilding Yggdrasil may require
significant network downloads). Images pin Yggdrasil to commit
`9a4acef1d6741b84cf038146f7778d90ce8134f4`.

## Headless Jason logging

The Bob container has no X11 display. A dedicated `docker/bob-logging.properties`
configures Java Util Logging's `ConsoleHandler` rather than Jason's GUI
`MASConsoleLogHandler`. The Dockerfile explicitly supplies this config through
`-Djava.util.logging.config.file` and sets `-Djava.awt.headless=true`.
This preserves Bob's AgentSpeak logic and emits his output to `docker compose logs bob`.

When upgrading the Dockerfile run `docker compose up --build --force-recreate`
(not merely `docker compose up`) so Bob's image is rebuilt.

## Jason collaboration request (prototype)

Bob now runs alongside Charlie, David, and Alice as real Jason agents.
Each body RDF description provides `demo:jasonAgentName` for local routing.
On selecting Charlie, Bob sends a Jason `achieve` message; Charlie's
`+!transport_fragile_goods` plan responds with `CHARLIE: CHECK`.
Alice and David declare their own request-triggerable goals but are not
requested by Bob in this scenario. **The goals do not move boxes or accept
commitments**; this stage only verifies successful intention triggering.
