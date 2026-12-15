#!/usr/bin/env python3
"""Stage all RDF and a Docker-configured Yggdrasil world into /out."""
import json
from pathlib import Path
from shutil import copy2

ROOT = Path("/input/yggdrasil")
OUT = Path("/out")
DATA = OUT / "data"
DATA.mkdir(parents=True, exist_ok=True)
# Only server-owned RDF resources live here. Agent bodies are packaged
# separately in the JaCaMo image under src/main/resources/bodies/.
for path in sorted((ROOT / "data").glob("*.ttl")):
    copy2(path, DATA / path.name)

template = (ROOT / "config.template.json").read_text()
config = json.loads(template.replace("__DATA__", "/opt/yggdrasil/data"))
# Docker publishes port 8080 through its bridge interface, not only loopback.
config["http-config"]["host"] = "0.0.0.0"
# Preserve the base URI from the selected environment configuration.
# The agent service shares the Yggdrasil network namespace in this deployment.
(OUT / "config.json").write_text(json.dumps(config, indent=2) + "\n")
print("Prepared", len(list(DATA.glob("*.ttl"))), "RDF resources for Docker")
