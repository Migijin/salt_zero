import os
import subprocess
from pathlib import Path

import pytest
import salt.grains.core
import salt.modules.aptpkg
import salt.states.pkg
import salt.utils.mount
import salt.utils.pkg.deb

import salt.loader
import salt.runners.winrepo
import salt.utils.event

pytestmark = pytest.mark.differential


def test_provider_imports(options, reference):
    if not reference:
        assert "compat" in Path(salt.utils.pkg.deb.__file__).parts
    assert callable(salt.runners.winrepo.update_git_repos)
    assert salt.modules.aptpkg.__virtualname__ == "pkg"
    assert callable(salt.states.pkg.installed)
    assert salt.grains.core.saltpath()["saltpath"] == salt.syspaths.INSTALL_DIR
    if not reference:
        assert "compat" in Path(salt.utils.mount.__file__).parts
    raw = salt.loader.raw_mod(options, "pkg_resource", None)
    assert callable(raw["pkg_resource.parse_targets"])


def test_account_lookup(call, user, compare):
    identity = call("one", "user.info", user)["one"]
    assert identity["uid"] == os.getuid()
    assert call("one", "user.primary_group", user) == {"one": "nogroup"}
    compare({"account": [identity["uid"], identity["gid"]]})


def test_scheduled_marker_and_cross_minion_mine(root, call, wait_for):
    wait_for(lambda: (root / "one" / "ran").exists())
    assert call("one", "mine.update") == {"one": True}
    wait_for(
        lambda: (
            call("two", "mine.get", "one", "grains.get") == {"two": {"one": "Debian"}}
        )
    )


def test_pillar_mask_and_target_isolation(call, compare):
    assert call("*", "pillar.get", "marker", "missing") == {
        "one": "**********",
        "two": "**********",
    }
    assert call("*", "pillar.get", "marker", "missing", unmask=True) == {
        "one": "synthetic",
        "two": "missing",
    }
    compare({"pillar": call("*", "pillar.get", "marker", "missing", unmask=True)})


def test_debian_grains(call, reference, compare):
    grains = call("one", "grains.items")["one"]
    assert grains["os"] == grains["os_family"] == "Debian"
    assert grains["fqdn"] and grains["host"]
    assert grains["kernel"] == "Linux" and grains["osmajorrelease"] == 13
    assert grains["osrelease"] == "13" and grains["oscodename"] == "trixie"
    assert (
        grains["osarch"]
        == subprocess.check_output(["dpkg", "--print-architecture"], text=True).strip()
    )
    assert grains["num_cpus"] > 0 and isinstance(grains["cpu_flags"], list)
    assert "127.0.0.1" in grains["ipv4"] and grains["id"] == "one"
    if not reference:
        assert (
            not {"disks", "gpus", "biosversion", "mem_total", "serialnumber"}
            & grains.keys()
        )
    compare(
        {
            "grains": {
                k: grains[k]
                for k in ("os", "os_family", "osarch", "kernel", "oscodename", "id")
            }
        }
    )


def test_apt_provider(call, compare):
    result = call("one", "test.provider", "pkg")
    assert result == {"one": "aptpkg"}
    compare({"provider": result})


def test_scheduled_inventory_not_explicit_mine(call, wait_for, compare):
    # network.fqdns is only in the scheduled kwargs. The explicit mine.update
    # in the marker scenario publishes grains.get alone.
    expected = {"one": {"fqdns": []}}
    wait_for(
        lambda: call("two", "mine.get", "one", "network.fqdns") == {"two": expected}
    )
    compare({"scheduled": call("two", "mine.get", "one", "network.fqdns")})


def test_minion_event_delivery(options, call, compare):
    tag = "contract/inventory/refresh"
    payload = {"revision": 2}
    with salt.utils.event.get_event("master", opts=options) as bus:
        assert call("one", "event.fire_master", payload, tag) == {"one": True}
        event = bus.get_event(wait=15, tag=tag, full=True)
    assert event and event["tag"] == tag
    assert event["data"]["id"] == "one"
    assert event["data"]["data"] == payload
    compare({"event": [event["tag"], event["data"]["id"], event["data"]["data"]]})
