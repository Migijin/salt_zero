"""Sanitized operations with real file, shell and Jinja effects."""

import json
import os
import stat

import pytest

pytestmark = pytest.mark.differential


def test_conditional_template_and_ordered_effects(root, states, call, compare):
    observations = {}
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
    compare(observations)


def test_guarded_replacement_and_removal(tmp_path, states, call, compare):
    area = tmp_path
    observations = {}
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
    compare(observations)


def test_account_requisites_and_inherited_directory_attributes(
    root, states, call, user, compare
):
    area = root / "owned"
    # Reuse the image account. No database or home directory writes are needed.
    (states / "owned.sls").write_text(
        """
primary:
  group.present:
    - name: nogroup
owner:
  user.present:
    - name: USER
    - shell: /usr/sbin/nologin
    - createhome: false
    - require:
      - group: primary
parent:
  file.directory:
    - name: ROOT
    - user: USER
    - group: nogroup
    - mode: '0750'
    - require:
      - user: owner
children:
  file.directory:
    - names:
      - ROOT/a
      - ROOT/b
    - use:
      - file: parent
    - require:
      - file: parent
reload:
  test.succeed_without_changes:
    - watch:
      - file: children
""".replace("ROOT", str(area)).replace("USER", user)
    )
    observed = {}
    for phase in ("preview", "apply", "repeat"):
        result = call("one", "state.sls", "owned", test=phase == "preview")["one"]
        assert isinstance(result, dict) and len(result) == 6, result
        items = sorted(result.values(), key=lambda item: item["__run_num__"])
        assert [item["__id__"] for item in items] == [
            "primary",
            "owner",
            "parent",
            "children",
            "children",
            "reload",
        ]
        assert all(item["result"] is True and not item["changes"] for item in items[:2])
        observed[phase] = [
            [item["name"], item["result"], bool(item["changes"])] for item in items
        ]
        if phase == "preview":
            assert items[2]["result"] is None
            assert all(item["result"] is not False for item in items)
            assert not area.exists()
            continue
        assert all(item["result"] is True for item in items), items
        assert all(bool(item["changes"]) == (phase == "apply") for item in items[2:]), (
            items
        )
        for path in (area, area / "a", area / "b"):
            info = path.stat()
            assert stat.S_ISDIR(info.st_mode)
            assert stat.S_IMODE(info.st_mode) == 0o750
            assert (info.st_uid, info.st_gid) == (os.getuid(), os.getgid())
    compare(observed)
