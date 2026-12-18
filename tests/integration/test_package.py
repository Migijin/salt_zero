"""Full loader replay. The pinned source lacks the extension's pillar API."""

import json
import os
import subprocess
import sys
import zipfile

import pytest
from adapter import verify_package

import salt.config
import salt.loader
import salt.loader.context
import salt.utils.entrypoints


@pytest.mark.package_replay
def test_private_distribution(tmp_path, monkeypatch):
    files = json.load(sys.stdin)
    verify_package(files)
    for name, source in files.items():
        path = tmp_path / name
        assert path.resolve() == path and path.is_relative_to(tmp_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("x") as stream:
            stream.write(source)
    # Only the builder needs setuptools. Do not import reference libraries
    # into the candidate interpreter.
    subprocess.run(
        [
            sys.executable,
            "-c",
            "from setuptools.build_meta import build_wheel; build_wheel('.')",
        ],
        cwd=tmp_path,
        env=dict(os.environ, PYTHONPATH="/refdeps"),
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        timeout=60,
    )
    (wheel,) = tmp_path.glob("*.whl")
    installed = tmp_path / "installed"
    installed.mkdir()
    with zipfile.ZipFile(wheel) as archive:
        for member in archive.namelist():
            assert (installed / member).resolve().is_relative_to(installed)
        archive.extractall(installed)
    monkeypatch.syspath_prepend(str(installed))
    salt.utils.entrypoints.iter_entry_points.__wrapped__.cache_clear()
    opts = salt.config.minion_config(str(tmp_path / "minion"))
    opts.update(
        cachedir=str(tmp_path),
        root_dir=str(tmp_path),
        resource_pillar_key="custom",
        pillar={"custom": {"tailscale": {"resource_ids": ["alpha", "beta"]}}},
    )
    resources = salt.loader.resource(opts, context={})
    assert "tailscale.init" in resources
    assert not resources["tailscale.initialized"]()
    resources["tailscale.init"](opts)
    try:
        assert resources["tailscale.initialized"]()
        assert list(resources["tailscale.discover"](opts)) == ["alpha", "beta"]
        for name in ("alpha", "beta"):
            context = salt.loader.context.resource_ctxvar
            token = context.set({"id": name, "type": "tailscale"})
            try:
                assert name in resources["tailscale.grains"]().values()
            finally:
                context.reset(token)
        assert context.get() == {}
    finally:
        resources["tailscale.shutdown"](opts)
    assert not resources["tailscale.initialized"]()
