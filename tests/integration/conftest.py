"""Shared offline Salt daemons and reference interpreter."""

import json
import os
import pwd
import signal
import socket
import subprocess
import sys
import time
from contextlib import suppress
from pathlib import Path

import pytest
import yaml

import salt._logging
import salt.client
import salt.config
import salt.key


@pytest.fixture(scope="session")
def reference():
    return "Z40_BASELINE" in os.environ


@pytest.fixture(scope="session", autouse=True)
def baseline(request, tmp_path_factory, reference):
    """Complete the selected reference tests before binding the candidate ports."""
    mode = os.getenv("Z40_DISPOSABLE")
    if mode in ("disposable", "mount_namespace"):
        if (
            not __debug__
            or not Path("/.dockerenv").is_file()
            or {n for _, n in socket.if_nameindex()} != {"lo"}
            or os.getuid() != 0
            or not all(item.get_closest_marker(mode) for item in request.session.items)
        ):
            pytest.exit("Use a fresh offline disposable test container", returncode=2)
        assert Path(salt.__file__).is_relative_to("/reference") == reference
        salt._logging.shutdown_temp_handler()
        return
    if (
        not __debug__
        or os.getuid() == 0
        or {n for _, n in socket.if_nameindex()} != {"lo"}
    ):
        pytest.exit("Use the unprivileged offline Debian test image", returncode=2)
    # Pytest now owns the logging handlers. Salt's import-time stream would
    # otherwise flush at interpreter exit after pytest closed its capture file.
    salt._logging.shutdown_temp_handler()
    if reference:
        assert Path(salt.__file__).is_relative_to("/reference")
        return Path(os.environ["Z40_BASELINE"])

    selected = [
        item.nodeid
        for item in request.session.items
        if item.get_closest_marker("differential")
    ]
    directory = tmp_path_factory.mktemp("reference")
    if selected:
        assert not Path(salt.__file__).is_relative_to("/reference")
        paths = ["/reference", "/refdeps", os.getenv("PYTHONPATH", "")]
        env = dict(
            os.environ,
            Z40_BASELINE=str(directory),
            PYTHONPATH=os.pathsep.join(filter(None, paths)),
        )
        subprocess.run(
            [sys.executable, "-m", "pytest", "-q", *selected],
            cwd=request.config.rootpath,
            env=env,
            check=True,
        )
    return directory


@pytest.fixture(scope="session")
def root(tmp_path_factory):
    return tmp_path_factory.mktemp("lab")


@pytest.fixture
def compare(baseline, reference, root, request):
    """Exchange only normalized JSON observations between interpreters."""

    def compare(observations):
        path = baseline / (request.node.name + ".json")
        data = json.dumps(observations, sort_keys=True).replace(str(root), "$ROOT")
        if reference:
            with path.open("x") as stream:
                stream.write(data)
        else:
            assert json.loads(data) == json.loads(path.read_text())

    return compare


@pytest.fixture(scope="session")
def user():
    return pwd.getpwuid(os.getuid()).pw_name


@pytest.fixture(scope="session")
def states(root):
    states = root / "states"
    pillar = root / "pillar"
    for path in (states, pillar):
        path.mkdir()
    (pillar / "top.sls").write_text("base:\n  'one':\n    - private\n")
    (pillar / "private.sls").write_text(
        "include:\n  - assigned\nmarker: synthetic\ncontract:\n  enabled: true\n"
    )
    (pillar / "assigned.sls").write_text(
        "{% if grains['os_family'] == 'Debian' %}\n"
        "contract:\n  owner: {{ grains['id'] }}\n  names: [first, second]\n"
        "  profiles:\n    base:\n      groups:\n        - rules:\n"
        "            - match:\n                ports: [80, 443]\n"
        "{% endif %}\n"
    )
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
    resource = extensions / "resources" / "fixture"
    (resource / "modules").mkdir(parents=True)
    (resource / "__init__.py").write_text(
        "from pathlib import Path\n"
        "def discover(opts):\n"
        "    path = Path(opts['root_dir']) / 'inventory'\n"
        "    return path.read_text().splitlines() if path.exists() else []\n"
        "def grains(): return {'id': __resource__['id']}\n"
    )
    (resource / "modules" / "identity.py").write_text(
        "def identity(): return [__resource__['id'], __opts__['id']]\n"
        "def read(): return [__resource__['id'], __minion__['grains.get']('id')]\n"
    )
    synced = states / "_modules"
    synced.mkdir()
    return states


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
            opts["auth.pam.python"] = sys.executable
            opts["auth.pam.service"] = "contract"
            opts.update(
                external_auth={"pam": {"nogroup%": [{"one": ["^test[.]ping$"]}]}},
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
                resource_types=["fixture"],
                mine_functions={"grains.get": ["os"]},
                schedule={
                    "inventory": {
                        "function": "mine.update",
                        "kwargs": {"mine_functions": {"network.fqdns": []}},
                        "seconds": 15,
                        "return_job": False,
                    },
                    "marker": {
                        "function": "file.touch",
                        "args": [str(directory / "ran")],
                        "seconds": 5,
                        "return_job": False,
                    },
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
        # PAM starts the physical interpreter, which can be outside the venv.
        env = dict(os.environ, PYTHONPATH=os.pathsep.join(sys.path))
        children.append(subprocess.Popen(cmd, start_new_session=True, env=env))
        if role == "master":
            time.sleep(3)
    return master


@pytest.fixture(scope="session")
def children():
    processes = []
    try:
        yield processes
    finally:
        # Minion keepalive forwards TERM. Signalling its whole group here
        # would schedule two shutdowns while the minion drains job returns.
        # Keep the master running until both supervisors have exited.
        timed_out = []
        for child in reversed(processes):
            child.terminate()
            try:
                child.wait(timeout=30)
            except subprocess.TimeoutExpired:
                os.killpg(child.pid, signal.SIGKILL)
                child.wait()
                timed_out.append(child.pid)
            finally:
                # Also cover orphan workers if a supervisor exited early.
                with suppress(ProcessLookupError):
                    os.killpg(child.pid, signal.SIGTERM)
        assert not timed_out, f"daemon shutdown timed out: {timed_out}"


@pytest.fixture(scope="session")
def options(root, children, states, user):
    master = start_daemons(
        root, children, root / "extensions", states, root / "pillar", user
    )
    return salt.config.master_config(str(master / "master"))


@pytest.fixture(scope="session")
def wait_for(children):
    def wait_for(check):
        for _ in range(100):
            assert all(p.poll() is None for p in children), "daemon exited"
            if check():
                return
            time.sleep(1)
        raise TimeoutError("daemon readiness")

    return wait_for


@pytest.fixture(scope="session")
def client(options, user, wait_for):
    key = Path(options["cachedir"]) / f".{user}_key"
    wait_for(key.exists)
    with salt.client.LocalClient(mopts=options) as client:
        assert client.key
        yield client


@pytest.fixture(scope="session")
def call(client, options, wait_for):
    """Accept each key separately. Check the denial before admitting minion two."""
    keys = salt.key.Key(options)

    def call(tgt, fun, *args, **kwargs):
        return client.cmd(
            tgt,
            fun,
            list(args),
            kwarg=kwargs,
            timeout=5 if fun == "test.ping" else 60,
        )

    wait_for(lambda: set(keys.list_keys()["minions_pre"]) == {"one", "two"})
    keys.accept(match="one")
    wait_for(lambda: call("one", "test.ping") == {"one": True})
    assert call("*", "test.ping") == {"one": True}
    assert keys.list_keys()["minions_pre"] == ["two"]
    keys.accept(match="two")
    wait_for(lambda: call("two", "test.ping") == {"two": True})
    return call


@pytest.fixture
def extension_package(tmp_path, monkeypatch):
    """Expose an installed-layout package through real metadata discovery."""
    import salt.utils.entrypoints

    package = tmp_path / "contract_extension"
    package.mkdir()
    (package / "__init__.py").touch()
    metadata = tmp_path / "contract_extension-1.dist-info"
    metadata.mkdir()
    (metadata / "METADATA").write_text("Name: contract-extension\nVersion: 1\n")
    (metadata / "entry_points.txt").write_text(
        "[salt.loader]\ncontract = contract_extension\n"
    )
    monkeypatch.syspath_prepend(str(tmp_path))
    clear = salt.utils.entrypoints.iter_entry_points.__wrapped__.cache_clear
    clear()
    try:
        yield package
    finally:
        clear()
        sys.modules.pop(package.name, None)
