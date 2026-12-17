"""Sanitized operations with real file, shell and Jinja effects."""

import json
import os
import stat


def operations(root, states, call, observations):
    area = root / "area"
    (states / "operations.sls").write_text(
        """
{% set query_map = {'C': 'config.get', 'G': 'grains.get', 'I': 'pillar.get'} %}
{% set query = namespace(query_method=query_map['I']) %}
{% set marker = salt[query.query_method]('marker', 'missing') %}
{% set platform = salt['grains.filter_by']({'Debian': 'deb'}, grain='os_family') %}
{% if platform == 'deb' and marker != 'missing' and salt[query_map['G']]('os') == 'Debian' and salt[query_map['C']]('id') == 'one' %}
directory:
  file.directory:
    - name: ROOT
    - mode: '0750'
    - require_in:
      - file: data
data:
  file.serialize:
    - name: ROOT/data
    - formatter: json
    - dataset:
        selected: {{ marker }}
        platform: {{ platform }}
    - mode: '0640'
link:
  file.symlink:
    - name: ROOT/current
    - target: ROOT/data
    - require:
      - file: data
record:
  cmd.run:
    - name: cat ROOT/current >> ROOT/effect
    - onlyif: test -L ROOT/current
    - onchanges:
      - file: link
    - unless: test -e ROOT/effect
{% else %}
unassigned:
  test.nop: []
{% endif %}
""".replace("ROOT", str(area))
    )
    high = call("one", "state.show_sls", "operations")["one"]
    assert set(high) == {"directory", "data", "link", "record"}, high
    assert set(call("two", "state.show_sls", "operations")["two"]) == {"unassigned"}
    observations["operations high"] = high
    assert not area.exists()
    for phase in ("preview", "apply", "repeat"):
        result = call("one", "state.sls", "operations", test=phase == "preview")["one"]
        assert isinstance(result, dict) and len(result) == 4, result
        ordered = sorted(result.values(), key=lambda item: item["__run_num__"])
        assert [item["__id__"] for item in ordered] == [
            "directory",
            "data",
            "link",
            "record",
        ]
        observations[phase] = [
            [i["__id__"], i["result"], bool(i["changes"])] for i in ordered
        ]
        if phase == "preview":
            assert not area.exists() and ordered[0]["result"] is None
            assert all(i["result"] is not False for i in ordered), result
            continue
        assert all(i["result"] is True for i in ordered), result
        assert all(bool(i["changes"]) == (phase == "apply") for i in ordered), result
        assert stat.S_IMODE(area.stat().st_mode) == 0o750
        assert stat.S_IMODE((area / "data").stat().st_mode) == 0o640
        assert os.readlink(area / "current") == str(area / "data")
        assert (area / "effect").read_bytes() == (area / "data").read_bytes()
        effect = json.loads((area / "effect").read_text())
        assert effect == {"selected": "synthetic", "platform": "deb"}
        observations["effect"] = effect
    print("conditional rendering, filesystem and command effects passed")

    old = area / "stale"
    old.write_text("obsolete")
    settings = area / "settings"
    settings.write_text("enabled=no\n")
    (states / "update.sls").write_text(
        """
configured:
  file.exists:
    - name: ROOT/settings
edit:
  file.replace:
    - name: ROOT/settings
    - pattern: '^enabled=no'
    - repl: 'enabled=yes'
    - backup: False
    - require:
      - file: configured
cleanup:
  file.absent:
    - name: ROOT/stale
    - onchanges:
      - file: edit
""".replace("ROOT", str(area))
    )
    for phase in ("preview", "apply", "repeat"):
        dry = phase == "preview"
        result = call("one", "state.sls", "update", test=dry)["one"]
        assert len(result) == 3, result
        items = {item["__id__"]: item for item in result.values()}
        assert items["configured"]["result"] is True
        for name in ("edit", "cleanup"):
            assert items[name]["result"] is (None if dry else True), result
            if not dry:
                assert bool(items[name]["changes"]) == (phase == "apply"), result
        assert settings.read_text() == ("enabled=no\n" if dry else "enabled=yes\n")
        assert old.exists() == dry
        observations["update " + phase] = [
            [name, item["result"], bool(item["changes"]), item["__run_num__"]]
            for name, item in sorted(items.items())
        ]
    print("guarded file replacement and removal passed")


def service_contract(root, observations):
    """Exercise stock service states without an init system or a host bus."""
    import salt.config
    import salt.loader

    opts = salt.config.minion_config(str(root / "unused-config"))
    opts.update(root_dir=str(root), cachedir=str(root), grains={"os": "Debian"})
    status = {"running": False, "enabled": False}
    events = []

    def transition(key, value):
        def apply(name):
            assert name == "fixture"
            events.append([key, value])
            status[key] = value
            return True

        return apply

    functions = {
        "service.available": lambda name: name == "fixture",
        "service.status": lambda name, sig=None: status["running"],
        "service.enabled": lambda name: status["enabled"],
        "service.disabled": lambda name: not status["enabled"],
        "service.start": transition("running", True),
        "service.stop": transition("running", False),
        "service.enable": transition("enabled", True),
        "service.disable": transition("enabled", False),
    }
    for action, desired in (("running", True), ("dead", False)):
        for phase in ("preview", "apply", "repeat"):
            dry = phase == "preview"
            states = salt.loader.states(
                dict(opts, test=dry),
                functions,
                {},
                {},
                loaded_base_name=f"contract.{action}.{phase}",
            )
            before = len(events)
            ret = states["service." + action]("fixture", enable=desired)
            assert ret["result"] is (None if dry else True), ret
            assert len(events) - before == (2 if phase == "apply" else 0), (events, ret)
            assert set(status.values()) == {not desired if dry else desired}
            observations[f"{action} {phase}"] = [ret["result"], ret["changes"]]
    observations["service effects"] = events
    print("service states with simulated init passed")
