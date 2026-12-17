"""Private local replay only. Never import or execute a checkout on the host."""

import ast
import hashlib
import json
import os
import socket
import sys
import tempfile
from pathlib import Path

# Digests cover the reviewed AST slices including defaults and decorators.
REVIEWED = {
    "mount": "3fd83b421783e6ba27c2ed2b97f7ab690a1306326f04a328f80444eab60871b9",
    "docker": "1156903609bbbac085886d43398a07f4c170b97ad820bd839e86495ba4deceaf",
    "policy": "c90c691fc3df180dde2716b0a388556b2f4d116a60f82d4c0f7a80c537acc9b7",
    "client": "12d6e546a71f63b4c5e6596f1255e123c82172b63bcb860b620f849163788f3d",
}


def verify(sources):
    if not isinstance(sources, dict) or sources.keys() != REVIEWED.keys():
        sys.exit("Missing reviewed provider")
    for kind, text in sources.items():
        if hashlib.sha256(text.encode()).hexdigest() != REVIEWED[kind]:
            sys.exit("Provider changed. Review before replay.")


def extract():
    if sys.stdout.isatty():
        sys.exit("Use a private pipe")
    sources = {}
    names = {
        "__virtual__",
        "filter_names",
        "policy_managed",
        "dns_managed",
        "enrolled",
        "serve_managed",
    }
    for path in [
        Path("/srv/salt/_modules/docker_container_pkg.py"),
        *Path("/srv/code").rglob("*.py"),
    ]:
        if path.is_symlink() or path.resolve() != path or not path.is_file():
            continue
        if any(
            folder in path.parts for folder in (".git", "venv", ".venv", "node_modules")
        ):
            continue
        data = path.read_bytes()
        if not any(
            marker in data
            for marker in (
                b"def client_usable(",
                b"def dns_managed(",
                b"def serve_managed(",
                b"def filter_names(",
            )
        ):
            continue
        selected = (
            {
                "__virtual__",
                "_ret",
                "_run",
                "_moosefs_mount",
                "_mountinfo_unescape",
                "client_usable",
            }
            if b"def client_usable(" in data
            else names
        )
        functions = [
            node
            for node in ast.parse(data).body
            if isinstance(node, ast.FunctionDef) and node.name in selected
        ]
        source = ast.unparse(ast.Module(body=functions, type_ignores=[]))
        for kind, digest in REVIEWED.items():
            if hashlib.sha256(source.encode()).hexdigest() == digest:
                sources[kind] = source
    verify(sources)
    json.dump(sources, sys.stdout)


def state_replay(root, sources, opts):
    import salt.loader

    # Distinct loaders keep host and resource virtual names separate.
    for kind in ("policy", "client"):
        base = root / kind
        states = base / "states"
        states.mkdir(parents=True)
        (states / "tailscale.py").write_text(
            'from salt.exceptions import CommandExecutionError\n__virtualname__ = "tailscale"\n'
            + sources[kind]
        )
        effects = []

        def reconcile(test, effects=effects):
            before = "policy" in effects
            if not before and not test:
                effects.append("policy")
            return {"in_sync": before, "revision": 1}

        def enroll(path, effects=effects):
            assert path == "/fixture"
            if "client" in effects:
                return False
            effects.append("client")
            return True

        functions = {
            "tailscale.policy_reconcile": reconcile,
            "tailscale.dns_diff": lambda: {"in_sync": False, "changes": {"dns": True}},
            "tailscale.status": lambda: {"backend_state": "NeedsLogin"},
            "tailscale.enroll": enroll,
            "tailscale.serve_diff": lambda: {"serve": True},
        }
        for phase in ("preview", "apply", "repeat"):
            dry = phase == "preview"
            config = dict(opts, extension_modules=str(base), test=dry)
            loaded = salt.loader.states(
                config, functions, {}, {}, loaded_base_name=f"contract.{kind}.{phase}"
            )
            if kind == "policy":
                change = loaded["tailscale.policy_managed"]("fixture")
                drift = loaded["tailscale.dns_managed"]("fixture")
            else:
                change = loaded["tailscale.enrolled"]("fixture", "/fixture")
                drift = loaded["tailscale.serve_managed"]("fixture")
            assert drift["result"] is (None if dry else False)
            assert bool(drift["changes"]) == (dry or kind == "policy")
            if not dry:
                assert "preview only" in drift["comment"]
            assert change["result"] is (None if dry else True)
            assert effects == ([] if dry else [kind])
            if not dry:
                assert bool(change["changes"]) == (phase == "apply")
        print(kind, "state dispatch and simulated API effects passed")


def mount_replay(root, source, opts, funcs):
    import salt.loader

    states = root / "mount" / "states"
    states.mkdir(parents=True)
    (states / "moosefs.py").write_text("import os\nimport re\n" + source)
    table = root / "mountinfo"
    table.write_text("")
    for dry in (True, False):
        config = dict(opts, test=dry, extension_modules=str(states.parent))
        loaded = salt.loader.states(
            config, funcs, {}, {}, loaded_base_name=f"contract.fs{dry}"
        )
        check = loaded["moosefs.client_usable"]
        absent = check(str(root), mountinfo=str(table))
        assert absent["result"] is (None if dry else False)
    table.write_text(f"1 0 0:1 / {root} rw - fuse.moosefs mfs#fixture rw\n")
    response = check(str(root), mountinfo=str(table))
    assert response["result"] is True and not response["changes"], response
    print("synthetic mount table and real bounded stat passed")


def replay():
    if (
        not __debug__
        or not os.getuid()
        or {n for _, n in socket.if_nameindex()} != {"lo"}
    ):
        sys.exit("Use the offline test image")
    sources = json.load(sys.stdin)
    verify(sources)
    source = sources["docker"].encode()
    import salt.config
    import salt.loader

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        modules = root / "modules"
        modules.mkdir()
        (modules / "docker_container_pkg.py").write_bytes(
            b'import fnmatch\n__virtualname__ = "docker_container_pkg"\n' + source
        )
        cli = root / "docker"
        cli.write_text(
            "#!/bin/sh\n"
            'test "$#" = 3 && test "$*" = \'info --format {{json .ServerVersion}}\' || exit 1\n'
            'echo info >> "$0.calls"\n'
            "echo '\"1.0\"'\n"
        )
        cli.chmod(0o700)
        os.environ["PATH"] = f"{tmp}:/usr/bin:/bin"
        opts = salt.config.minion_config(str(root / "minion"))
        opts.update(root_dir=tmp, cachedir=tmp, module_dirs=[str(modules)])
        funcs = salt.loader.minion_mods(opts)
        names = funcs["docker_container_pkg.filter_names"](
            ["app2", "app1", "db", "app1", "app-old"],
            include=["app*"],
            exclude=["*-old"],
        )
        assert names == ["app1", "app2"], names
        assert (root / "docker.calls").read_text().splitlines() == ["info"]
        mount_replay(root, sources["mount"], opts, funcs)
        state_replay(root, sources, opts)
        print(salt.__file__, "reviewed provider selection and filtering passed")


if __name__ == "__main__":
    if sys.argv[1:] == ["extract"]:
        extract()
    elif sys.argv[1:] == ["replay"]:
        replay()
    else:
        sys.exit("Specify extract or replay")
