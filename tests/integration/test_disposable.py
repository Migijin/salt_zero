"""One fresh Docker layer per runtime. No host volumes or credentials."""

import grp
import json
import os
import pwd
import stat
import subprocess
import sys
from pathlib import Path

import pytest
import yaml


@pytest.fixture
def apply(tmp_path):
    root = tmp_path / "states"
    root.mkdir()
    (tmp_path / "minion").write_text(
        yaml.safe_dump(
            {
                "id": "offline",
                "file_client": "local",
                "root_dir": str(tmp_path),
                "file_roots": {"base": [str(root)]},
                "pillar_roots": {"base": []},
                "cachedir": str(tmp_path / "cache"),
                "user": "root",
            }
        )
    )

    def run(sls, dry=False):
        (root / "fixture.sls").write_text(sls)
        proc = subprocess.run(
            [
                sys.executable,
                "-c",
                "from salt.scripts import salt_call; salt_call()",
                "--local",
                "-c",
                str(tmp_path),
                "--out=json",
                "state.sls",
                "fixture",
                f"test={dry}",
            ],
            check=False,
            timeout=90,
            text=True,
            capture_output=True,
        )
        assert proc.returncode == 0, (proc.stdout, proc.stderr[-1500:])
        result = json.loads(proc.stdout)["local"]
        assert isinstance(result, dict) and result, result
        assert all(
            i["result"] is True or (dry and i["result"] is None)
            for i in result.values()
        ), result
        return {i["__id__"]: i for i in result.values()}

    return run


@pytest.mark.disposable
def test_account_membership_and_ownership(apply, tmp_path):
    path = tmp_path / "owned"
    sls = f"""
team:
  group.present:
    - name: zteam
member:
  user.present:
    - name: zmember
    - shell: /bin/sh
    - groups: [zteam]
    - createhome: false
    - require:
      - group: team
owned:
  file.managed:
    - name: {path}
    - contents: owned
    - user: zmember
    - group: zteam
    - mode: '0640'
    - require:
      - user: member
"""
    path.write_text("initial")
    assert apply(sls, True)["team"]["result"] is None
    with pytest.raises(KeyError):
        pwd.getpwnam("zmember")
    with pytest.raises(KeyError):
        grp.getgrnam("zteam")
    assert path.stat().st_uid == 0 and path.read_text() == "initial"
    assert all(item["changes"] for item in apply(sls).values())
    account = pwd.getpwnam("zmember")
    team = grp.getgrnam("zteam")
    assert account.pw_shell == "/bin/sh" and "zmember" in team.gr_mem
    info = path.stat()
    assert (info.st_uid, info.st_gid, stat.S_IMODE(info.st_mode)) == (
        account.pw_uid,
        team.gr_gid,
        0o640,
    )
    assert not any(i["changes"] for i in apply(sls).values())


@pytest.mark.disposable
def test_local_deb_lifecycle(apply, tmp_path):
    repo = Path("/tmp/contract-debs")
    repo.mkdir(mode=0o755)
    control = repo / "build/DEBIAN"
    control.mkdir(parents=True)
    payload = repo / "build/usr/share/zfixture/value"
    payload.parent.mkdir(parents=True)
    installed = Path("/usr/share/zfixture/value")
    # Restrict apt itself, including Salt's subprocesses, to the private repository.
    with Path("/etc/apt/apt.conf.d/99contract").open("x") as stream:
        stream.write(
            'Dir::Etc::sourcelist "/etc/apt/sources.list.d/contract.list";\nDir::Etc::sourceparts "-";\n'
        )
    home = tmp_path / "gnupg"
    home.mkdir(mode=0o700)
    gpg = ["gpg", "--batch", "--homedir", str(home)]
    subprocess.run(
        [
            *gpg,
            "--passphrase",
            "",
            "--quick-gen-key",
            "Fixture <test@example.invalid>",
            "ed25519",
            "sign",
            "1d",
        ],
        check=True,
    )
    key = repo / "key.gpg"
    key.write_bytes(subprocess.check_output([*gpg, "--export"]))
    source = Path("/etc/apt/sources.list.d/contract.list")
    entry = f"deb [signed-by={key}] file:{repo} ./"
    config = f"""
repository:
  pkgrepo.managed:
    - name: '{entry}'
    - file: {source}
    - refresh: false
"""
    assert apply(config, True)["repository"]["result"] is None
    assert not source.exists()
    assert apply(config)["repository"]["changes"]
    assert source.read_text().split() == entry.split()
    assert not apply(config)["repository"]["changes"]

    def inventory():
        return subprocess.check_output(
            ["dpkg-query", "-W", "-f=" + "${Package}=${Version}\n"], text=True
        ).splitlines()

    baseline = inventory()
    previous = None
    for version, action in (
        ("1.0", "installed"),
        ("2.0", "installed"),
        ("3.0", "latest"),
        ("4.0", "uptodate"),
    ):
        (control / "control").write_text(
            f"Package: zfixture\nVersion: {version}\nArchitecture: all\nMaintainer: Test <test@example.invalid>\nDescription: fixture\n"
        )
        payload.write_text(version)
        subprocess.run(
            ["dpkg-deb", "--build", "build", f"fixture-{version}.deb"],
            cwd=repo,
            check=True,
        )
        index = subprocess.check_output(["dpkg-scanpackages", "."], cwd=repo)
        (repo / "Packages").write_bytes(index)
        release = subprocess.check_output(["apt-ftparchive", "release", "."], cwd=repo)
        (repo / "Release").write_bytes(release)
        update = ["apt-get", "--error-on=any", "update"]
        if version == "1.0":
            unsigned = subprocess.run(
                update, check=False, capture_output=True, timeout=60
            )
            assert unsigned.returncode != 0 and b"not signed" in unsigned.stderr
        subprocess.run(
            [*gpg, "--yes", "--clearsign", "--output", "InRelease", "Release"],
            cwd=repo,
            check=True,
        )
        subprocess.run(update, check=True, timeout=60)
        sls = f"zfixture:\n  pkg.{action}:\n    - refresh: false\n"
        if action == "installed":
            sls += f"    - version: '{version}'\n"
        if action == "uptodate":
            simulation = subprocess.check_output(
                ["apt-get", "-s", "upgrade"], text=True
            )
            assert [
                line.split()[1]
                for line in simulation.splitlines()
                if line.startswith("Inst ")
            ] == ["zfixture"]
        assert apply(sls, True)["zfixture"]["result"] is None
        if version == "1.0":
            assert not installed.exists()
        else:
            assert installed.read_text() == previous
        assert apply(sls)["zfixture"]["changes"]
        assert installed.read_text() == version
        assert sorted(inventory()) == sorted([*baseline, f"zfixture={version}"])
        previous = version
        assert not apply(sls)["zfixture"]["changes"]
    remove = "zfixture:\n  pkg.removed: []\n"
    assert apply(remove, True)["zfixture"]["result"] is None and installed.exists()
    assert apply(remove)["zfixture"]["changes"]
    assert not installed.exists()
    assert not apply(remove)["zfixture"]["changes"]
    assert inventory() == baseline


@pytest.mark.mount_namespace
def test_tmpfs_mount_persistence_and_removal(apply, tmp_path):
    # The test must be inside a separate mount namespace from Docker init.
    assert not Path("/proc/1/ns/mnt").samefile("/proc/self/ns/mnt")
    assert os.statvfs("/").f_flag & os.ST_RDONLY
    assert Path("/tmp").is_mount() and tmp_path.resolve().is_relative_to("/tmp")
    assert not any(
        "shared:" in line
        for line in Path("/proc/self/mountinfo").read_text().splitlines()
    )
    target = tmp_path / "data"
    target.mkdir()
    table = tmp_path / "fstab"
    table.touch()
    sls = f"""
volume:
  mount.mounted:
    - name: {target}
    - device: tmpfs
    - fstype: tmpfs
    - opts: nodev,nosuid
    - persist: true
    - config: {table}
"""
    assert apply(sls, True)["volume"]["result"] is None
    assert not table.read_text() and not target.is_mount()
    assert apply(sls)["volume"]["changes"]
    assert target.is_mount()
    assert table.read_text().split()[:3] == ["tmpfs", str(target), "tmpfs"]
    (target / "volatile").touch()
    assert not apply(sls)["volume"]["changes"]
    remove = f"""
volume:
  mount.unmounted:
    - name: {target}
    - persist: true
    - config: {table}
"""
    assert apply(remove)["volume"]["changes"]
    assert not target.is_mount() and not (target / "volatile").exists()
    assert str(target) not in table.read_text()


@pytest.mark.disposable
def test_service_watch_restart_and_stop(apply, tmp_path):
    script = Path("/etc/init.d/zfixture")
    script.parent.mkdir(exist_ok=True)
    # The minimal image has no boot runlevel. Exercise the provider's
    # documented container fallback while using the real Debian service CLI.
    runlevel = Path("/usr/local/bin/runlevel")
    with runlevel.open("x") as stream:
        stream.write("#!/bin/sh\necho unknown\n")
    runlevel.chmod(0o755)
    log = tmp_path / "actions"
    pid = tmp_path / "pid"
    # Disposable SysV script controlling a real long-running process.
    with script.open("x") as stream:
        stream.write(f"""#!/bin/sh
set -eu
case "$1" in
 status) test -s {pid} && kill -0 "$(cat {pid})";;
 start) sleep 600 </dev/null >/dev/null 2>&1 & echo $! >{pid}; echo start >>{log};;
 stop) kill "$(cat {pid})"; rm {pid}; echo stop >>{log};;
 restart) echo restart >>{log}; "$0" stop; "$0" start;;
 *) exit 1;;
esac
""")
    script.chmod(0o755)
    config = tmp_path / "config"
    sls = f"""
config:
  file.managed:
    - name: {config}
    - contents: initial
    - watch_in:
      - service: zfixture
zfixture:
  service.running: []
"""
    apply(sls, True)
    assert not log.exists() and not config.exists()
    assert apply(sls)["zfixture"]["changes"]
    assert log.read_text().splitlines() == ["start"]
    old = pid.read_text()
    changed = sls.replace("initial", "changed")
    apply(changed, True)
    assert pid.read_text() == old and config.read_text() == "initial\n"
    assert apply(changed)["zfixture"]["changes"]
    assert pid.read_text() != old and config.read_text() == "changed\n"
    assert not any(i["changes"] for i in apply(changed).values())
    assert apply("zfixture:\n  service.dead: []\n")["zfixture"]["changes"]
    assert not pid.exists()
    assert log.read_text().splitlines() == ["start", "restart", "stop", "start", "stop"]
