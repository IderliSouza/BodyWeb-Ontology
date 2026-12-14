## Docker Compose (recommended)

```bash
cd experiments/jacamo-yggdrasil
docker compose up --build
```

This builds **both** Yggdrasil and JaCaMo/Jena from source, loads the complete
RDF environment, waits for DockA to respond over HTTP, and runs unchanged Bob.
First stop any existing host Yggdrasil on port 8080. Docker Compose alone is
sufficient: no host Gradle, Java, or manually generated config is required.
Full details: [docker/README.md](docker/README.md).

---

# JaCaMo + Yggdrasil + BodyWeb (experimental)

**Status:** integration exercised manually with three bodies; Docker Compose
build/run workflow provided. The existing Python SHACL experiment remains available
in `../shacl-navigation/`. This branch does not change `main`.

## Architecture

- **Yggdrasil** serves *real HTTP RDF resources*: Warehouse, DockA,
  ZoneB, and the static artifacts CharlieBody, Box01 and a dereferenceable local vocabulary.
- **Bob** runs in **Jason/JaCaMo** with an internal goal: box01 at ZoneB.
- A **CArtAgO artifact** (`BodyWebClientArtifact.java`) performs HTTP GET,
  parses RDF using Apache Jena, evaluates the recommended-context and capacity
  constraints through **Jena SHACL**, and returns three independent results.
- **Jason** decides whether a discovered body is a potential collaborator.
  No transport is performed, and Charlie does not accept a commitment.

### 1. Start Yggdrasil (separate terminal)

Requires Java 21+, Gradle 8.9+, and an Internet connection for dependencies.
Clone the upstream platform separately, e.g.:

```bash
git clone https://github.com/Interactions-HSG/yggdrasil.git
cd yggdrasil
./gradlew shadowJar
```

From your BodyWeb-Ontology checkout, generate an absolute-path config:

```bash
python3 experiments/jacamo-yggdrasil/yggdrasil/prepare.py
```

Back in the upstream `yggdrasil` directory, launch the built Yggdrasil
fat-JAR, using the **absolute path** printed by `prepare.py`:

```bash
java -jar build/libs/yggdrasil-0.0.0-SNAPSHOT-all.jar -conf /ABSOLUTE/PATH/TO/BodyWeb-Ontology/experiments/jacamo-yggdrasil/yggdrasil/config.local.json
```

The example uses `environment.enabled=false`, as documented by Yggdrasil,
to create a **static RDF environment** for a first discovery-only experiment.
This still uses real Yggdrasil workspace and artifact resources. It does NOT
create Yggdrasil-side CArtAgO artifact instances or register Charlie as a
running agent. JaCaMo runs Bob in a separate process.

Verify the platform's actual resource paths before running Bob:

```bash
curl -H 'Accept: text/turtle' http://localhost:8080/workspaces/warehouse
curl -H 'Accept: text/turtle' http://localhost:8080/workspaces/DockA
curl -H 'Accept: text/turtle' http://localhost:8080/workspaces/DockA/artifacts/charlieBody
curl -H 'Accept: text/turtle' http://localhost:8080/workspaces/DockA/artifacts/box01
```

If your Yggdrasil build maps nested workspaces/artifacts differently, adapt
the documented resource URLs in `bob.asl` and the RDF data files. Those
exact deployed URLs have not been independently exercised here.

### 2. Run Bob in JaCaMo (second terminal)

In `BodyWeb-Ontology/experiments/jacamo-yggdrasil`:

```bash
gradle runBob
```

The Gradle build uses JaCaMo 1.3.0 and Apache Jena 5.3.0.
If Gradle is unavailable, you may use an existing compatible Gradle wrapper
from a JaCaMo-generated project. Java 21 is required.

Bob runs: `scanWorkspace(DockA)` → `bodyAt` → `assess`
→ Jason decides `potential_collaborator(Body)`.

### Design limitations

1. The SHACL shapes are served together with the CharlieBody RDF document,
   using dereferenceable fragment IRIs (`#FragileGoodsContext`,
   `#LoadWithinCapacity`). The fragment is resolved from the fetched graph.
2. The context is evaluated on Box01; the capacity precondition is evaluated on
   Bob's *locally prepared* RDF assessment that joins QUDT mass/capacity data.
   No SHACL-SPARQL query is used.
3. Goal/postcondition matching is an **explicit implementation rule** looking
   for `sh:path demo:currentWorkspace` and `sh:equals demo:destination`.
   It does not claim general action-effect reasoning.
4. Only the mass/capacity precondition is checked; route, reachability,
   availability, commitment and real transportation are out of scope.
5. The scenario focuses on ObservableAffordance. No nonfunctional TD action
   endpoint is advertised here; direct InteractionAffordances can be added
   when a real operation on Charlie is implemented.
6. The external JaCaMo artifact and Yggdrasil workspace **are different
   runtimes**. Future work could enable Yggdrasil-side CArtAgO integration
   and register Charlie as a live agent.

References: [Yggdrasil README](https://github.com/Interactions-HSG/yggdrasil),
[JaCaMo Getting Started](https://jacamo-lang.github.io/getting-started).

The domain-specific classes and properties use fragment IRIs under
`http://localhost:8080/workspaces/warehouse/artifacts/vocabulary#` so the
browser can resolve their RDF definitions by fetching that artifact.

## Three-body discovery test (Bob code unchanged)

The DockA environment now contains **three different bodies**. The previously
matching `FragileTransportSignifier` has moved from Charlie to Alice:

| Body | Signifier | Declared ability | Context | Capacity SHACL | Postcondition matches Bob |
| --- | --- | --- | --- | --- | --- |
| Charlie | SmallParcelSignifier | LightParcelCarryingAbility, 10 kg | false (box01 is not a SmallParcel) | false (15 > 10 kg) | false |
| David | FastHandlingSignifier | FastCargoCarryingAbility, 30 kg | true | true | false (only fast handling) |
| Alice | FragileTransportSignifier | FragileGoodsCarryingAbility, 20 kg | true | true | true |

**Expected Bob outcome:** find 3 bodies, evaluate each, and register **only
`aliceBody`** as a potential collaborator. This tests that Bob does not
hard-code Charlie or simply select the first encountered signifier.
The order in the output is not guaranteed because RDF is a set of triples.
Note that Bob's goal-compatibility check is deliberately a hard-coded
recognition of a SHACL destination-equality pattern, not general planning.

No changes were made to `bob.asl` or `BodyWebClientArtifact.java`.

**Important: restart the Yggdrasil server** after pulling changes. Its
`config.local.json` is generated locally and must be rebuilt:

```bash
cd ~/BodyWeb-Ontology
git pull origin experiment/jacamo-yggdrasil
python3 experiments/jacamo-yggdrasil/yggdrasil/prepare.py
```

Restart the Java Yggdrasil process, then run Bob again in a separate terminal.
