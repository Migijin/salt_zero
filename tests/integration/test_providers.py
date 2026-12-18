"""Real unprivileged local provider operations."""

import subprocess
import tarfile

import pytest

pytestmark = pytest.mark.differential


def test_pinned_and_listed_packages(call, compare):
    version = subprocess.check_output(
        ["dpkg-query", "-W", "-f=${Version}", "base-files"], text=True
    )
    assert version and call("one", "pkg.version", "base-files") == {"one": version}
    observations = {}
    for name, kwargs in [
        ("base-files", {"version": version}),
        ("packages", {"pkgs": ["base-files", "bash"]}),
    ]:
        result = call(
            "one", "state.single", "pkg.installed", name, refresh=False, **kwargs
        )["one"]
        assert len(result) == 1, result
        item = next(iter(result.values()))
        assert item["result"] is True and item["changes"] == {}, item
        observations[name] = [item["result"], item["changes"]]
    compare(observations)


def test_local_checkout_and_config(root, states, call, compare):
    repo = root / "origin"
    target = root / "checkout"
    repo.mkdir()

    def git(*args, cwd=repo):
        return subprocess.check_output(["git", *args], cwd=cwd, text=True).strip()

    git("init", "-b", "main")
    (repo / "tracked").write_text("first\n")
    git("add", "tracked")
    git(
        "-c",
        "user.name=Fixture",
        "-c",
        "user.email=fixture@example.invalid",
        "commit",
        "-m",
        "first",
    )
    (states / "checkout.sls").write_text(f"""
source:
  git.latest:
    - name: {repo.as_uri()}
    - target: {target}
    - require_in:
      - git: setting
setting:
  git.config_set:
    - name: contract.flag
    - value: configured
    - repo: {target}
    - onlyif: test -d {target}/.git
""")
    observations = {}
    for phase in ("preview", "apply", "repeat", "update"):
        if phase == "update":
            (repo / "tracked").write_text("next\n")
            git(
                "-c",
                "user.name=Fixture",
                "-c",
                "user.email=fixture@example.invalid",
                "commit",
                "-am",
                "next",
            )
        result = call("one", "state.sls", "checkout", test=phase == "preview")["one"]
        assert isinstance(result, dict) and len(result) == 2, result
        items = sorted(result.values(), key=lambda i: i["__run_num__"])
        assert [i["__id__"] for i in items] == ["source", "setting"]
        observations[phase] = [[i["result"], bool(i["changes"])] for i in items]
        if phase == "preview":
            assert items[0]["result"] is None and items[1]["result"] is not False, (
                result
            )
            assert not target.exists()
            continue
        assert all(i["result"] is True for i in items), items
        assert bool(items[0]["changes"]) == (phase != "repeat")
        assert bool(items[1]["changes"]) == (phase == "apply")
        assert git("rev-parse", "HEAD", cwd=target) == git("rev-parse", "HEAD")
        assert git("config", "--local", "contract.flag", cwd=target) == "configured"
        assert (target / "tracked").read_bytes() == (repo / "tracked").read_bytes()
    compare(observations)


def test_archive_and_disposable_fstab(root, states, call, compare):
    archive = states / "bundle.tar"
    payload = root / "payload"
    payload.write_bytes(b"fixture\n")
    with tarfile.open(archive, "w") as stream:
        stream.add(payload, arcname="bundle/file")
    target = root / "unpacked"
    table = root / "fstab"
    table.touch()
    (states / "bundle.sls").write_text(f"""
unpack:
  archive.extracted:
    - name: {target}
    - source: salt://bundle.tar
entry:
  mount.fstab_present:
    - name: /dev/fixture
    - fs_file: {target}/bundle
    - fs_vfstype: ext4
    - config: {table}
    - mount: false
    - require:
      - archive: unpack
""")
    observed = {}
    for phase in ("preview", "apply", "repeat"):
        result = call("one", "state.sls", "bundle", test=phase == "preview")["one"]
        assert isinstance(result, dict) and len(result) == 2, result
        items = sorted(result.values(), key=lambda i: i["__run_num__"])
        assert [i["__id__"] for i in items] == ["unpack", "entry"]
        observed[phase] = [[i["result"], bool(i["changes"])] for i in items]
        if phase == "preview":
            assert all(i["result"] is None for i in items), items
            assert not target.exists() and not table.read_bytes()
            continue
        assert all(
            i["result"] is True and bool(i["changes"]) == (phase == "apply")
            for i in items
        ), items
        assert (target / "bundle/file").read_bytes() == payload.read_bytes()
        assert table.read_text().split() == [
            "/dev/fixture",
            str(target / "bundle"),
            "ext4",
            "defaults",
            "0",
            "0",
        ]
    compare(observed)
