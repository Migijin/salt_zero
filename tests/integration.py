import json
import os
import pwd
import secrets
import signal
import socket
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import salt.grains.core
import salt.modules.aptpkg
import salt.modules.kmod
import salt.states.pkg
import salt.utils.mount
import salt.utils.pkg.deb
import yaml
from operations import operations, service_contract

import salt.auth
import salt.auth.pam
import salt.client
import salt.config
import salt.key
import salt.loader
import salt.loader.context
import salt.minion
import salt.runners.winrepo
import salt.utils.dateutils
import salt.utils.extmods
import salt.utils.minions
import salt.utils.platform


def candidate_checks(root):
    assert salt.utils.dateutils.strftime("2002/12/25") == "2002-12-25"
    assert salt.utils.dateutils.strftime("2025-12-31T15:01:02") == "2025-12-31"
    assert salt.utils.dateutils.date_cast("1040814000").timestamp() == 1040814000
    for setting in (
        {"file_roots": {"dev": [str(root)]}},
        {"multimaster": True},
        {"cluster_id": "demo"},
        {"beacons": {"demo": {}}},
        {"engines": ["demo"]},
        {"reactor": ["demo"]},
        {"order_masters": True},
        {"eauth_tokens.cache_driver": "rediscluster"},
        {"cache": "mmap_cache"},
        {"fileserver_backend": ["gitfs"]},
    ):
        try:
            salt.config.apply_master_config({"root_dir": str(root), **setting})
        except salt.exceptions.SaltConfigurationError:
            continue
        raise AssertionError(f"unsupported setting accepted: {setting}")
    try:
        salt.utils.extmods.sync({}, "modules", saltenv="base,dev")
    except salt.exceptions.SaltConfigurationError:
        pass
    else:
        raise AssertionError("multi-environment extension sync accepted")
    with patch("salt.utils.path.which", side_effect=lambda name: name):
        assert (
            salt.modules.kmod._get_modules_conf()
            == "/etc/modules-load.d/salt_managed.conf"
        )
    with patch("salt.utils.path.which", return_value=None):
        assert salt.modules.kmod._get_modules_conf() == "/etc/modules"


def exercise(root: Path, children: list) -> None:
    reference = os.environ["CONTRACT_RUNTIME"] == "reference"
    assert Path(salt.__file__).is_relative_to("/reference") == reference
    print("runtime", os.environ["CONTRACT_RUNTIME"], salt.__file__)
    observations = {}
    service_contract(root, observations)
    if not reference:
        candidate_checks(root)
    user = pwd.getpwuid(os.getuid()).pw_name
    states = root / "states"
    pillar = root / "pillar"
    for path in (states, pillar):
        path.mkdir()
    (pillar / "top.sls").write_text("base:\n  'one':\n    - private\n")
    (pillar / "private.sls").write_text("marker: synthetic\n")
    (states / "top.sls").write_text("include:\n  - assignments\n")
    (states / "assignments.sls").write_text("base:\n  '*':\n    - example\n")
    target = root / "output"
    (states / "source").write_text("{{ pillar['marker'] }}\n")
    (states / "example.sls").write_text(f"""
copy:
  file.managed:
    - name: {target}
    - source: salt://source
    - template: jinja
    - require:
      - pkg: installed
installed:
  pkg.installed:
    - name: base-files
    - refresh: False
""")
    (states / "failure.sls").write_text(f"""
fail:
  test.fail_without_changes: []
blocked:
  file.managed:
    - name: {root}/forbidden
    - require:
      - test: fail
""")
    extensions = root / "extensions"
    extensions.mkdir()
    (extensions / "sample.py").write_text(
        '__virtualname__ = "sample_alias"\n'
        '__func_alias__ = {"read_": "read"}\n'
        "def __virtual__(): return __virtualname__\n"
        'def read_(): return __salt__["grains.get"]("os_family")\n'
    )
    synced = states / "_modules"
    synced.mkdir()
    master = start_daemons(root, children, extensions, states, pillar, user)
    options = salt.config.master_config(str(master / "master"))
    check_runtime(root, reference, options, observations)
    remote_checks(
        root, reference, options, observations, children, synced, states, user
    )


def stage_probe(synced):
    (synced / "probe.py").write_text(
        'def lookup(): return [__grains__["id"], __salt__["sample_alias.read"](), 1]\n'
    )


def start_daemons(root, children, extensions, states, pillar, user):
    master = root / "master"
    for name in ("master", "one", "two"):
        role = "master" if name == "master" else "minion"
        directory = root / name
        directory.mkdir()
        opts = {
            "user": user,
            "root_dir": str(directory),
            "log_level": "warning",
            "interface": "127.0.0.1",
            "publish_port": 24505,
            "ret_port": 24506,
            "worker_threads": 3,
            "transport": "zeromq",
        }
        if role == "master":
            opts.update(
                file_roots={"base": [str(states)]},
                # New SLS and module names are published between jobs.
                fileserver_list_cache_time=0,
                pillar_roots={"base": [str(pillar)]},
                auto_accept=False,
            )
        else:
            opts.update(
                id=name,
                module_dirs=[str(extensions)],
                mine_functions={"grains.get": ["os"]},
                schedule={
                    "marker": {
                        "function": "file.touch",
                        "args": [str(directory / "ran")],
                        "seconds": 5,
                        "return_job": False,
                    }
                },
                master="127.0.0.1",
                master_port=24506,
                acceptance_wait_time=1,
                random_reauth_delay=1,
            )
        (directory / role).write_text(yaml.safe_dump(opts))
        cmd = [
            sys.executable,
            "-c",
            f"from salt.scripts import salt_{role}; salt_{role}()",
            "-c",
            str(directory),
        ]
        children.append(subprocess.Popen(cmd, start_new_session=True))
        if role == "master":
            time.sleep(3)
    return master


def check_runtime(root, reference, options, observations):
    from salt.utils.resource_registry import get_registry

    check_access(options)
    if not reference:
        with salt.auth.LoadAuth({**options, "external_auth": {"pam": {}}}) as auth:
            token = secrets.token_hex(32)
            record = {"eauth": "pam", "name": "fixture", "expire": time.time() + 60}
            auth.cache.store("tokens", token, record, expires=60)
            assert auth.authenticate_token({"token": token}) == record
            auth.cache.store("tokens", token, {**record, "expire": 1})
            assert not auth.authenticate_token({"token": token})
            assert token not in auth.list_tokens()

        native = salt.utils.platform.native_os
        assert native("Linux", "ubuntu", "master") == "Ubuntu"
        assert native("Linux", "raspbian", "minion") == "Raspbian"
        assert native("Darwin", "", "minion") == "MacOS"
        assert native("Windows", "", "minion") == "Windows"
        for kernel, distro, role in (
            ("Linux", "fedora", "minion"),
            ("Windows", "", "master"),
            ("FreeBSD", "", "minion"),
            ("Darwin", "", "master"),
        ):
            try:
                native(kernel, distro, role)
            except SystemExit as exc:
                assert "Unsupported" in str(exc)
            else:
                raise AssertionError((kernel, distro, role))

    context = salt.loader.context.resource_ctxvar
    plugins = root / "plugins"
    vm = plugins / "resources" / "vm"
    vm.mkdir(parents=True)
    (vm / "__init__.py").write_text(
        'def grains(): return {"id": __resource__["id"], "os": "FreeBSD"}\n'
    )
    plugin_opts = {**options, "extension_modules": str(plugins)}
    fixture = SimpleNamespace(resource_funcs=salt.loader.resource(plugin_opts))
    assert salt.minion.Minion._collect_resource_grains(fixture, {"vm": ["a", "b"]}) == {
        "vm:a": {"id": "a", "os": "FreeBSD"},
        "vm:b": {"id": "b", "os": "FreeBSD"},
    }
    assert context.get() == {}
    registry = get_registry(options)
    registry.register_minion("fixture", {"vm": ["old"], "disk": ["a"]})
    registry.register_minion_chunk("fixture", {"vm": ["b"]}, True, "vm", 1)
    assert registry.has_srn("vm", "old")
    get_registry(options).register_minion_chunk(
        "fixture", {"vm": ["a"]}, False, "vm", 0
    )
    ids = registry.get_resource_ids_by_type("vm")
    assert (sorted(ids) if reference else ids) == ["a", "b"], ids
    observations["inventory"] = sorted(ids)
    assert registry.get_managing_minions_for_srn("vm", "a") == ["fixture"]
    matcher = salt.utils.minions.CkMinions(options)
    assert sorted(matcher.check_minions("T@vm", "compound")["minions"]) == ["a", "b"]
    if not reference:
        assert "compat" in Path(salt.utils.pkg.deb.__file__).parts
    assert callable(salt.runners.winrepo.update_git_repos)
    assert sorted(registry.resolve_bare_resource_id("a")) == [
        ("disk", "a"),
        ("vm", "a"),
    ]
    registry.register_minion("fixture", {})
    assert not registry.has_srn("vm", "a")
    assert salt.modules.aptpkg.__virtualname__ == "pkg"
    assert callable(salt.states.pkg.installed)
    assert salt.grains.core.saltpath()["saltpath"] == salt.syspaths.INSTALL_DIR
    if not reference:
        assert "compat" in Path(salt.utils.mount.__file__).parts
    raw = salt.loader.raw_mod(options, "pkg_resource", None)
    assert callable(raw["pkg_resource.parse_targets"])


def remote_checks(
    root, reference, options, observations, children, synced, states, user
):
    target = root / "output"
    keys = salt.key.Key(options)
    for _ in range(90):
        if (Path(options["cachedir"]) / f".{user}_key").exists():
            break
        time.sleep(1)
    with salt.client.LocalClient(mopts=options) as client:
        assert client.key

        def call(tgt, fun, *args, **kwargs):
            return client.cmd(
                tgt,
                fun,
                list(args),
                kwarg=kwargs,
                timeout=5 if fun == "test.ping" else 60,
            )

        def wait_for(check):
            for _ in range(100):
                assert all(p.poll() is None for p in children), "daemon exited"
                if check():
                    return
                time.sleep(1)
            raise TimeoutError("daemon readiness")

        wait_for(lambda: set(keys.list_keys()["minions_pre"]) == {"one", "two"})
        keys.accept(match="one")
        wait_for(lambda: call("one", "test.ping") == {"one": True})
        assert call("*", "test.ping") == {"one": True}
        assert keys.list_keys()["minions_pre"] == ["two"]
        keys.accept(match="two")
        wait_for(lambda: call("two", "test.ping") == {"two": True})
        print("authentication passed")
        assert client.cmd(
            "G@os:Debian and one", "test.ping", tgt_type="compound", timeout=30
        ) == {"one": True}
        identity = call("one", "user.info", user)["one"]
        assert identity["uid"] == os.getuid()
        assert call("one", "user.primary_group", user) == {"one": "nogroup"}
        observations["account"] = [identity["uid"], identity["gid"]]
        wait_for(lambda: (root / "one" / "ran").exists())
        assert call("one", "mine.update") == {"one": True}
        wait_for(
            lambda: (
                call("two", "mine.get", "one", "grains.get")
                == {"two": {"one": "Debian"}}
            )
        )
        print("scheduler and mine passed")
        assert call("*", "pillar.get", "marker", "missing") == {
            "one": "**********",
            "two": "**********",
        }
        assert call("*", "pillar.get", "marker", "missing", unmask=True) == {
            "one": "synthetic",
            "two": "missing",
        }
        grains = call("one", "grains.items")["one"]
        assert grains["os"] == grains["os_family"] == "Debian"
        assert grains["fqdn"] and grains["host"]
        assert grains["kernel"] == "Linux" and grains["osmajorrelease"] == 13
        assert grains["osrelease"] == "13" and grains["oscodename"] == "trixie"
        assert (
            grains["osarch"]
            == subprocess.check_output(
                ["dpkg", "--print-architecture"], text=True
            ).strip()
        )
        assert grains["num_cpus"] > 0 and isinstance(grains["cpu_flags"], list)
        assert "127.0.0.1" in grains["ipv4"] and grains["id"] == "one"
        if not reference:
            assert (
                not {"disks", "gpus", "biosversion", "mem_total", "serialnumber"}
                & grains.keys()
            )
        assert call("one", "sample_alias.read") == {"one": "Debian"}
        assert call("one", "test.provider", "pkg") == {"one": "aptpkg"}
        print("pillar isolation, grains and compatibility providers passed")
        observations["grains"] = {
            k: grains[k]
            for k in ("os", "os_family", "osarch", "kernel", "oscodename", "id")
        }
        observations["provider"] = call("one", "test.provider", "pkg")
        observations["pillar"] = call(
            "*", "pillar.get", "marker", "missing", unmask=True
        )
        observations["high"] = call("one", "state.show_sls", "example")["one"]
        observations["low"] = call("one", "state.show_low_sls", "example")["one"]
        assert set(observations["high"]) == {"installed", "copy"}, observations["high"]
        assert {chunk["__id__"] for chunk in observations["low"]} == {
            "installed",
            "copy",
        }
        applied = False
        for dry in (True, False, False):
            result = call("one", "state.highstate", test=dry)["one"]
            assert len(result) == 2, result
            pkg, copy = sorted(result.values(), key=lambda item: item["__run_num__"])
            assert pkg["name"] == "base-files" and pkg["result"] is True
            assert copy["name"] == str(target)
            if dry:
                assert copy["result"] is None and not target.exists()
            else:
                assert (
                    copy["result"] is True and target.read_text().strip() == "synthetic"
                )
                assert bool(copy["changes"]) == (not applied)
            observations.setdefault("apply", []).append(semantic(result))
            applied = not dry
        result = call("one", "state.sls", "failure")["one"]
        assert len(result) == 2 and all(
            item["result"] is False for item in result.values()
        )
        assert "requisite" in str(result).lower() and not (root / "forbidden").exists()
        observations["failure"] = semantic(result)
        assert not (root / "forbidden").exists()
        print("highstate, ordering, dry run, idempotence and failure passed")
        extensions_contract(options, call, wait_for, synced, observations)
        operations(root, states, call, observations)
        Path(os.environ["CONTRACT_OUTPUT"]).write_text(
            json.dumps(observations, sort_keys=True).replace(str(root), "$ROOT")
        )


def semantic(result):
    return [
        [item["__id__"], item["name"], item["result"], bool(item["changes"])]
        for item in sorted(result.values(), key=lambda item: item["__run_num__"])
    ]


def check_access(options):
    token = secrets.token_hex()
    path = Path("/tmp/contract-token")
    with path.open("x") as stream:
        os.fchmod(stream.fileno(), 0o600)
        stream.write(token)
    try:
        with patch.dict(os.environ, PYTHONPATH=os.pathsep.join(sys.path)), patch.object(
            salt.auth.pam,
            "__opts__",
            {"auth.pam.service": "contract", "auth.pam.python": sys.executable},
            create=True,
        ):
            assert salt.auth.pam.auth("nobody", token)
            assert not salt.auth.pam.auth("nobody", token + "wrong")
    finally:
        path.unlink()
    matcher = salt.utils.minions.CkMinions(options)
    assert matcher.auth_check(["test.ping"], "test.ping", [], "one")
    assert not matcher.auth_check(["test.ping"], "cmd.run", ["true"], "one")
    print("PAM and function ACL passed")


def extensions_contract(options, call, wait_for, synced, observations):
    stage_probe(synced)
    synced_modules = call("*", "saltutil.sync_modules", refresh=True)
    assert set(synced_modules) == {"one", "two"}, synced_modules
    assert all("modules.probe" in modules for modules in synced_modules.values()), (
        synced_modules
    )
    wait_for(lambda: call("one", "probe.lookup") == {"one": ["one", "Debian", 1]})

    def lookup(name):
        with salt.client.LocalClient(mopts=options.copy()) as client:
            return client.cmd(name, "probe.lookup", timeout=30)

    with ThreadPoolExecutor(2) as pool:
        results = list(pool.map(lookup, ("one", "two")))
    assert results == [{"one": ["one", "Debian", 1]}, {"two": ["two", "Debian", 1]}], (
        results
    )
    observations["concurrent"] = results
    (synced / "probe.py").write_text(
        'def lookup(): return [__grains__["id"], __salt__["sample_alias.read"](), 22]\n'
    )
    assert call("one", "saltutil.sync_modules", refresh=True)
    wait_for(lambda: lookup("one") == {"one": ["one", "Debian", 22]})
    assert lookup("two") == results[1]
    print("nested sync, concurrent dispatch and refresh isolation passed")


if __name__ == "__main__":
    if (
        not __debug__
        or os.getuid() == 0
        or {name for _, name in socket.if_nameindex()} != {"lo"}
    ):
        sys.exit(
            "Run unprivileged inside the isolated test image with assertions enabled"
        )
    processes = []
    with tempfile.TemporaryDirectory() as tmp:
        try:
            exercise(Path(tmp), processes)
        finally:
            for child in reversed(processes):
                if child.poll() is None:
                    os.killpg(child.pid, signal.SIGTERM)
            for child in processes:
                try:
                    child.wait(timeout=30)
                except subprocess.TimeoutExpired:
                    os.killpg(child.pid, signal.SIGKILL)
                    child.wait()
                    raise
