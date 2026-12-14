#!/usr/bin/env python3
"""Generate absolute-path Yggdrasil startup config without modifying upstream."""
import json
from pathlib import Path
base = Path(__file__).resolve().parent
data = (base / "data").resolve().as_posix()
template = (base / "config.template.json").read_text()
result = base / "config.local.json"
result.write_text(json.dumps(json.loads(template.replace("__DATA__", data)), indent=2) + "\n")
print("Yggdrasil configuration:", result)
print("Start Yggdrasil with: java -jar <its-all.jar> -conf", result)
