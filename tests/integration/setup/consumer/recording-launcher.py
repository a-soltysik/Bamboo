import json
import os
import subprocess
import sys


expected = json.loads(os.environ.get("BAMBOO_SETUP_LAUNCHER_ARGS", "[]"))
if sys.argv[1:1 + len(expected)] != expected:
    raise SystemExit(f"launcher arguments changed: {sys.argv[1:1 + len(expected)]!r}")
compiler_command = sys.argv[1 + len(expected):]
with open(os.environ["BAMBOO_SETUP_LAUNCHER_LOG"], "a", encoding="utf-8") as log:
    log.write(f"toolchain-launcher:{json.dumps(expected)}\n")
raise SystemExit(subprocess.call(compiler_command))
