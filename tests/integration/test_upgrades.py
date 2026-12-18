"""Real package states with an offline two-package inventory."""

import pytest

import salt.config
import salt.exceptions
import salt.loader

pytestmark = pytest.mark.differential


@pytest.mark.parametrize("action", ["latest", "uptodate"])
def test_upgrade_preview_failure_recovery_and_convergence(action, tmp_path, compare):
    opts = salt.config.minion_config(str(tmp_path / "minion"))
    opts.update(root_dir=str(tmp_path), cachedir=str(tmp_path), grains={"os": "Debian"})
    versions = {"old": "1", "current": "2"}
    changes = {"old": {"old": "1", "new": "2"}}
    writes = []
    observed = {}

    def available(**kwargs):
        return {"old": "2"} if versions["old"] == "1" else {}

    def version(*names, **kwargs):
        if len(names) == 1:
            return versions[names[0]]
        return {name: versions[name] for name in names}

    def write(pkgs, refresh, **kwargs):
        assert pkgs == (["old"] if action == "latest" else None)
        assert refresh is False
        writes.append(pkgs)
        if len(writes) == 1:
            raise salt.exceptions.CommandExecutionError("offline lock")
        versions["old"] = "2"
        return changes.copy()

    functions = {
        "pkg.version": version,
        "pkg.latest_version": lambda *names, **kwargs: available(),
        "pkg.list_upgrades": available,
        "pkg.list_repo_pkgs": lambda *names: {"old": ["2", "1"]},
        "pkg.install": write,
        "pkg.upgrade": write,
    }
    kwargs = {"pkgs": ["old", "current"]} if action == "latest" else {}
    for phase, expected, calls in [
        ("preview", None, 0),
        ("failure", False, 1),
        ("retry", True, 2),
        ("repeat", True, 2),
    ]:
        loader = salt.loader.states(
            dict(opts, test=phase == "preview"),
            functions,
            {},
            {},
            loaded_base_name=f"contract.{action}.{phase}",
        )
        loader.inject_globals = {"__env__": "base"}
        ret = loader["pkg." + action]("inventory", refresh=False, **kwargs)
        assert ret["result"] is expected, ret
        assert ret["changes"] == (changes if phase in ("preview", "retry") else {}), ret
        assert len(writes) == calls
        assert versions == {"old": "2" if calls == 2 else "1", "current": "2"}
        if phase == "failure":
            assert "offline lock" in ret["comment"]
        observed[phase] = [ret["result"], ret["changes"], versions.copy()]
    compare(observed)
