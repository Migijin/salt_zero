"""Synthetic assigned branches and concurrent per-job pillar overrides."""

from concurrent.futures import ThreadPoolExecutor

import pytest

import salt.client

pytestmark = pytest.mark.differential


def test_nested_pillar_compilation(call, compare):
    result = call("*", "pillar.items", unmask=True)
    assert set(result) == {"one", "two"}
    assert all("_errors" not in values for values in result.values())
    expected = {"enabled": True, "names": ["first", "second"], "owner": "one"}
    expected["profiles"] = {
        "base": {"groups": [{"rules": [{"match": {"ports": [80, 443]}}]}]}
    }
    assert result["one"]["contract"] == expected
    assert call(
        "*",
        "pillar.get",
        "contract:profiles:base:groups:0:rules:0:match:ports:1",
        "absent",
        unmask=True,
    ) == {"one": 443, "two": "absent"}
    assert "contract" not in result["two"]
    assert call("*", "pillar.get", "contract:names:1", "absent", unmask=True) == {
        "one": "second",
        "two": "absent",
    }
    compare({"compiled": result["one"]["contract"]})


def test_concurrent_state_overrides(root, states, options, call, compare):
    # A successful run requires both jobs to be inside cmd.run simultaneously.
    (states / "overlap.sls").write_text(
        """
{% set job = salt['pillar.get']('job') %}
ready:
  cmd.run:
    - name: |
        touch ROOT/{{ job.name }}.ready
        for i in $(seq 1 200); do
          if test -f ROOT/{{ job.peer }}.ready; then exit 0; fi
          sleep 0.1
        done
        exit 1
write:
  file.managed:
    - name: ROOT/{{ job.name }}.result
    - contents: '{{ job.name }}:{{ pillar.contract.owner }}'
    - require:
      - cmd: ready
""".replace("ROOT", str(root))
    )

    def run(pair):
        name, peer = pair
        with salt.client.LocalClient(mopts=options.copy()) as client:
            result = client.cmd(
                "one",
                "state.sls",
                ["overlap"],
                kwarg={
                    "concurrent": True,
                    "pillar": {"job": {"name": name, "peer": peer}},
                },
                timeout=60,
            )["one"]
        assert isinstance(result, dict) and len(result) == 2, result
        ordered = sorted(result.values(), key=lambda item: item["__run_num__"])
        assert [item["__id__"] for item in ordered] == ["ready", "write"]
        assert all(item["result"] is True for item in ordered), result
        assert ordered[0]["changes"]["retcode"] == 0
        target = root / f"{name}.result"
        assert ordered[1]["name"] == str(target)
        assert target.read_text() == f"{name}:one\n"
        return target.read_text()

    with ThreadPoolExecutor(2) as pool:
        values = list(pool.map(run, [("left", "right"), ("right", "left")]))
    assert call("*", "pillar.get", "job", "absent", unmask=True) == {
        "one": "absent",
        "two": "absent",
    }
    compare({"overlap": values})
