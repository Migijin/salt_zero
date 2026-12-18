"""Real persistent minion lifecycle and independently scheduled operations."""

import os
import subprocess
import sys

import pytest

import salt.key

pytestmark = pytest.mark.differential


def test_minion_reconnects_with_accepted_key(children, call, options, wait_for):
    keys = salt.key.Key(options)
    fingerprint = keys.finger("two")
    process = children[2]
    process.terminate()
    process.wait(timeout=30)
    try:
        assert call("one", "test.ping") == {"one": True}
        offline = call("two", "test.ping")
        assert set(offline) == {"two"}
        assert offline["two"].startswith("Minion did not return. [No response]")
    finally:
        children[2] = subprocess.Popen(
            process.args,
            start_new_session=True,
            env=dict(os.environ, PYTHONPATH=os.pathsep.join(sys.path)),
        )
    wait_for(lambda: call("two", "test.ping") == {"two": True})
    assert set(keys.list_keys()["minions"]) == {"one", "two"}
    assert not keys.list_keys()["minions_pre"]
    assert keys.finger("two") == fingerprint
    assert call("two", "pillar.get", "marker", "absent", unmask=True) == {
        "two": "absent"
    }


def test_overlapping_schedules_and_cancellation(root, call, wait_for):
    area = root / "overlap"
    area.mkdir()
    # Both jobs must see the peer before either exits. Remove each marker
    # after its bounded rendezvous so a later serial run cannot count.
    script = area / "meet"
    script.write_text("""#!/bin/sh
set -eu
cd "$(dirname "$0")"
touch "$1.ready"
trap 'rm -f "$1.ready"' EXIT
for n in $(seq 1 200); do
    if test -f "$2.ready"; then
        touch "$1.seen"
        sleep 1
        exit 0
    fi
    sleep 0.1
done
exit 1
""")
    script.chmod(0o700)
    jobs = ("alpha", "beta")
    for name, peer in zip(jobs, reversed(jobs)):
        response = call(
            "one",
            "schedule.add",
            name,
            function="cmd.run",
            seconds=5,
            job_args=[f"{script} {name} {peer}"],
            persist=False,
            return_job=False,
        )["one"]
        assert response["result"] is True, response
    wait_for(lambda: all((area / f"{name}.seen").exists() for name in jobs))
    for name in jobs:
        assert (
            call("one", "schedule.delete", name, persist=False)["one"]["result"] is True
        )
    remaining = call("one", "schedule.list", return_yaml=False, show_all=True)["one"]
    assert "marker" in remaining and not set(jobs).intersection(remaining)
    wait_for(lambda: not list(area.glob("*.ready")))
    for name in jobs:
        (area / f"{name}.seen").unlink()
    # Observe two normal scheduler ticks after removal.
    marker = root / "one/ran"
    for _ in range(2):
        marker.unlink(missing_ok=True)
        wait_for(marker.exists)
    assert not list(area.glob("*.seen")) and not list(area.glob("*.ready"))
