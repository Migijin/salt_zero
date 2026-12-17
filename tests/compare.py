"""Run each runtime in a fresh interpreter, including all daemon children."""

import json
import os
import socket
import subprocess
import sys
import tempfile
from pathlib import Path


def run(runtime, out):
    env = dict(os.environ, CONTRACT_RUNTIME=runtime, CONTRACT_OUTPUT=str(out))
    if runtime == "reference":
        env["PYTHONPATH"] = os.pathsep.join(
            ["/reference", "/refdeps", env.get("PYTHONPATH", "")]
        ).rstrip(os.pathsep)
    subprocess.run([sys.executable, "-u", "/work/integration.py"], env=env, check=True)
    return json.loads(out.read_text())


if __name__ == "__main__":
    if (
        not __debug__
        or not os.getuid()
        or {n for _, n in socket.if_nameindex()} != {"lo"}
    ):
        sys.exit("Use the unprivileged offline integration image")
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        reference = run("reference", root / "reference.json")
        candidate = run("candidate", root / "candidate.json")
        assert reference.keys() == candidate.keys()
        for key, expected in reference.items():
            assert candidate[key] == expected, (key, expected, candidate[key])
            print("matched", key)
