"""Private local replay only. Never import or execute a checkout on the host."""

import ast
import hashlib
import json
import sys
from pathlib import Path

import tomllib

# Digests cover the reviewed AST slices including defaults and decorators.
REVIEWED = {
    "uv": "02dc3bc5fe75db7183bd14c3e62e755afbf69b31899027139f7d423ac1b962de",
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
        Path("/srv/salt/_modules/uv_tool_pkg.py"),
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
                b"def _install_targets(",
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
        if path.name == "uv_tool_pkg.py":
            selected = {
                "__virtual__",
                "_install_targets",
                "install",
                "version",
                "list_pkgs",
            }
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


# Original packaging metadata and all eight Python files. No SLS, README,
# generated build files or repository configuration enter the sandbox.
PACKAGE_DIGEST = "4c499ac02c3262c9a8b55c035779102b2f76de7c3e2c96b6d7dac0873c6adc8a"


def verify_package(files):
    if (
        hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()
        != PACKAGE_DIGEST
    ):
        sys.exit("Package changed. Review before replay.")


def package():
    if sys.stdout.isatty():
        sys.exit("Use a private pipe")
    for project in Path("/srv/code").glob("*/pyproject.toml"):
        if project.resolve() != project or not project.is_file():
            continue
        metadata = tomllib.loads(project.read_text())
        entries = (
            metadata.get("project", {}).get("entry-points", {}).get("salt.loader", {})
        )
        for module in entries.values():
            if not all(part.isidentifier() for part in module.split(".")):
                continue
            root = project.parent / "src" / Path(*module.split("."))
            if root.resolve() != root or root.name != "tailscale":
                continue
            files = {}
            for source in [project, *root.rglob("*.py")]:
                if source.resolve() != source or not source.is_file():
                    sys.exit("Unexpected source path")
                files[source.relative_to(project.parent).as_posix()] = (
                    source.read_text()
                )
            verify_package(files)
            json.dump(files, sys.stdout)
            return
    sys.exit("Reviewed package unavailable")


if __name__ == "__main__":
    if sys.argv[1:] == ["extract"]:
        extract()
    elif sys.argv[1:] == ["package"]:
        package()
    else:
        sys.exit("Specify extract or package and pipe to offline pytest")
