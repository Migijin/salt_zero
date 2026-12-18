"""Generated includes, ownership, service-style watches and provider effects."""

import os
import stat

import pytest

pytestmark = pytest.mark.differential


def test_generated_includes_and_notification(states, call, compare, user):
    (states / "generated.sls").write_text(
        """
{% set names = salt['pillar.get']('contract:names', []) %}
{% if names and salt['file.file_exists']('/bin/sh') and 'cmd.retcode' in salt['sys.list_functions']('cmd') and salt['cmd.retcode']('true') == 0 %}
include:
{% for name in names %}
  - branch_{{ name }}
{% endfor %}
{% else %}
fallback:
  test.show_notification:
    - text: Unassigned
{% endif %}
"""
    )
    for name in ("first", "second"):
        (states / f"branch_{name}.sls").write_text(
            """
{% set info = salt['user.info']('USER') %}
NAME:
  test.show_notification:
    - text: "{{ salt['file.gid_to_group'](info.gid) }}-NAME"
""".replace("USER", user).replace("NAME", name)
        )
    results = call("*", "state.sls", "generated")
    assert set(results) == {"one", "two"}
    observed = {}
    for target, expected in {
        "one": {"first": "nogroup-first", "second": "nogroup-second"},
        "two": {"fallback": "Unassigned"},
    }.items():
        items = results[target]
        assert isinstance(items, dict), items
        assert all(i["result"] is True and not i["changes"] for i in items.values())
        observed[target] = {i["__id__"]: i["comment"] for i in items.values()}
        assert observed[target] == expected
    compare(observed)


def test_template_context_recursive_copy_and_triggers(
    root, states, call, compare, user
):
    source = states / "tree"
    (source / "sub").mkdir(parents=True)
    (source / "sub" / "item").write_text("{{ label }}\n")
    (states / "template").write_text("{{ label }} {{ suffix }}\n")
    area = root / "templated"
    (states / "templates.sls").write_text(
        """
settings:
  file.managed:
    - name: ROOT/settings
    - makedirs: true
    - source: salt://template
    - template: jinja
    - defaults:
        label: default
        suffix: retained
    - context:
        label: override
    - mode: '0640'
    - user: USER
    - group: nogroup
    - order: 1
    - watch_in:
      - test: reload
    - onchanges_in:
      - cmd: changed
tree:
  file.recurse:
    - name: ROOT/copy
    - source: salt://tree
    - template: jinja
    - context:
        label: nested
    - require:
      - file: settings
reload:
  test.succeed_without_changes: []
changed:
  cmd.run:
    - name: echo triggered >> ROOT/log
    - shell: /bin/sh
    - require:
      - file: tree
once:
  cmd.run:
    - name: echo created >> ROOT/once
    - creates: ROOT/once
    - require:
      - file: settings
""".replace("ROOT", str(area)).replace("USER", user)
    )
    observed = {}
    for phase in ("preview", "apply", "repeat", "repair"):
        if phase == "repair":
            (area / "settings").write_text("drift")
        result = call("one", "state.sls", "templates", test=phase == "preview")["one"]
        assert isinstance(result, dict) and len(result) == 5, result
        items = {i["__id__"]: i for i in result.values()}
        assert items["settings"]["__run_num__"] == 0
        observed[phase] = {
            k: [v["result"], bool(v["changes"]), v["__run_num__"]]
            for k, v in items.items()
        }
        if phase == "preview":
            assert not area.exists()
            assert items["settings"]["result"] is None
            assert all(i["result"] is not False for i in result.values()), result
            continue
        assert all(i["result"] is True for i in result.values()), result
        for name in ("settings", "reload", "changed"):
            assert bool(items[name]["changes"]) == (phase != "repeat"), items
        for name in ("tree", "once"):
            assert bool(items[name]["changes"]) == (phase == "apply"), items
        target = area / "settings"
        assert target.read_text() == "override retained\n"
        assert stat.S_IMODE(target.stat().st_mode) == 0o640
        assert (target.stat().st_uid, target.stat().st_gid) == (
            os.getuid(),
            os.getgid(),
        )
        assert (area / "copy/sub/item").read_text() == "nested\n"
        assert (area / "once").read_text() == "created\n"
        assert (area / "log").read_text() == "triggered\n" * (
            2 if phase == "repair" else 1
        )
    compare(observed)


def test_render_failure_blocks_actions_and_can_recover(root, states, call, compare):
    target = root / "rendered"
    (states / "guarded.sls").write_text(
        """
early:
  file.managed:
    - name: ROOT/rendered
    - contents: accepted
{% if not salt['pillar.get']('enabled', False) %}
{% do salt['test.exception']('contract prerequisite missing') %}
{% endif %}
""".replace("ROOT", str(root))
    )
    for dry in (True, False):
        failure = call("one", "state.sls", "guarded", test=dry)["one"]
        assert isinstance(failure, list) and any(
            "contract prerequisite missing" in error for error in failure
        ), failure
        assert not target.exists()

    outcomes = []
    for dry in (True, False, False):
        result = call(
            "one", "state.sls", "guarded", test=dry, pillar={"enabled": True}
        )["one"]
        assert isinstance(result, dict) and len(result) == 1, result
        item = next(iter(result.values()))
        assert item["__id__"] == "early"
        outcomes.append([item["result"], bool(item["changes"])])
        if dry:
            assert not target.exists()
        else:
            assert target.read_text() == "accepted\n"
    assert outcomes[0][0] is None
    assert outcomes[1:] == [[True, True], [True, False]]
    compare({"recovery": outcomes})
