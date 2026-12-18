"""Offline replay of privately supplied, digest-checked functions."""

import json
import sys

import pytest
from adapter import verify

import salt.config
import salt.loader

pytestmark = pytest.mark.private


@pytest.fixture(scope="session")
def sources():
    data = json.load(sys.stdin)
    verify(data)
    return data


@pytest.fixture
def opts(tmp_path):
    config = salt.config.minion_config(str(tmp_path / "minion"))
    config.update(
        root_dir=str(tmp_path),
        cachedir=str(tmp_path),
        module_dirs=[str(tmp_path / "modules")],
        grains={"os": "Debian", "os_family": "Debian", "kernel": "Linux"},
    )
    return config


@pytest.fixture
def modules(tmp_path):
    path = tmp_path / "modules"
    path.mkdir()
    return path


@pytest.mark.parametrize("kind", ["policy", "client"])
def test_tailscale_reconciliation(kind, extension_package, sources, opts):
    for provider, base in (
        ("client", extension_package),
        ("policy", extension_package / "resources" / "policy"),
    ):
        states = base / "states"
        states.mkdir(parents=True)
        (states / "tailscale.py").write_text(
            'from salt.exceptions import CommandExecutionError\n__virtualname__ = "tailscale"\n'
            + sources[provider]
        )
    if kind == "policy":
        opts["resource_type"] = "policy"
    effects = []

    def reconcile(test):
        before = "policy" in effects
        if not before and not test:
            effects.append("policy")
        return {"in_sync": before, "revision": 1}

    def enroll(path):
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
        config = dict(opts, test=dry)
        loaded = salt.loader.states(
            config, functions, {}, {}, loaded_base_name=f"contract.{kind}.{phase}"
        )
        if kind == "policy":
            assert "tailscale.enrolled" not in loaded
            change = loaded["tailscale.policy_managed"]("fixture")
            drift = loaded["tailscale.dns_managed"]("fixture")
        else:
            assert "tailscale.policy_managed" not in loaded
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


def test_moosefs_mount_check(tmp_path, sources, opts):
    source = sources["mount"]
    root = tmp_path
    funcs = salt.loader.minion_mods(opts)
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


def test_uv_package_install(modules, sources, opts):
    (modules / "uv_tool_pkg.py").write_text(
        """from salt.exceptions import CommandExecutionError
__virtualname__ = "uv_tool_pkg"
_inventory = {}
def _resolve(user):
    return {"user": "fixture"}, "uv"
def _installed(uv, context):
    return _inventory.copy()
def _run(uv, command, context):
    assert command == ["tool", "install", "example@1.2", "--python", "3.13", "--color", "never"]
    assert not _inventory
    _inventory["example"] = "1.2"
    return {"retcode": 0}
"""
        + sources["uv"]
    )
    funcs = salt.loader.minion_mods(opts)
    assert funcs["uv_tool_pkg.version"]("example") == ""
    for dry in (True, False):
        loaded = salt.loader.states(
            dict(opts, test=dry), funcs, {}, {}, loaded_base_name=f"contract.tool{dry}"
        )
        loaded.inject_globals = {"__low__": {"__id__": "install-tool"}}
        ret = loaded["module.run"](
            **{
                "uv_tool_pkg.install": [
                    {"name": "example"},
                    {"version": "1.2"},
                    {"python": "3.13"},
                ]
            }
        )
        assert ret["result"] is (None if dry else True), ret
        assert funcs["uv_tool_pkg.version"]("example") == ("" if dry else "1.2")
    assert funcs["uv_tool_pkg.install"]("example", version="1.2") == {}
    assert funcs["uv_tool_pkg.version"]("example", "missing") == {
        "example": "1.2",
        "missing": "",
    }


def test_docker_filter_names(tmp_path, monkeypatch, sources, modules, opts):
    root = tmp_path
    source = sources["docker"].encode()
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
    monkeypatch.setenv("PATH", f"{tmp_path}:/usr/bin:/bin")
    funcs = salt.loader.minion_mods(opts)
    names = funcs["docker_container_pkg.filter_names"](
        ["app2", "app1", "db", "app1", "app-old"],
        include=["app*"],
        exclude=["*-old"],
    )
    assert names == ["app1", "app2"], names
    assert (root / "docker.calls").read_text().splitlines() == ["info"]
