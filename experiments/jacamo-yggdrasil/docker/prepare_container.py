#!/usr/bin/env python3
"""Stage all RDF and a Docker-configured Yggdrasil world into /out."""
import json
from pathlib import Path
from shutil import copy2

ROOT = Path("/input/yggdrasil")
OUT = Path("/out")
DATA = OUT / "data"
DATA.mkdir(parents=True, exist_ok=True)
# Never bundle agent-owned body descriptions into the Yggdrasil server image.
# They live with the agents, under src/main/resources/bodies/.
for path in sorted((ROOT / "data").glob("*.ttl")):
    if path.name in {"charlie.ttl", "david.ttl", "alice.ttl"}:
        continue
    copy2(path, DATA / path.name)

template = (ROOT / "config.template.json").read_text()
config = json.loads(template.replace("__DATA__", "/opt/yggdrasil/data"))
# Docker publishes port 8080 through its bridge interface, not only loopback.
config["http-config"]["host"] = "0.0.0.0"
# Keep the existing RDF IRIs and Bob plans *unchanged*. Bob shares this
# service's networking namespace and can resolve localhost:8080.
config["http-config"]["base-uri"] = "http://localhost:8080/"
(OUT / "config.json").write_text(json.dumps(config, indent=2) + "\n")
print("Prepared", len(list(DATA.glob("*.ttl"))), "RDF resources for Docker")
