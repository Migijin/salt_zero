from types import SimpleNamespace

import pytest

import salt.loader.context
import salt.minion
import salt.utils.minions
from salt.utils.resource_registry import get_registry

pytestmark = pytest.mark.differential


def test_resource_grains_reset_context(tmp_path, options):
    context = salt.loader.context.resource_ctxvar
    plugins = tmp_path / "plugins"
    vm = plugins / "resources" / "vm"
    vm.mkdir(parents=True)
    (vm / "__init__.py").write_text(
        'def grains(): return {"id": __resource__["id"], "os": "FreeBSD"}\n'
    )
    plugin_opts = {**options, "extension_modules": str(plugins)}
    fixture = SimpleNamespace(resource_funcs=salt.loader.resource(plugin_opts))
    assert salt.minion.Minion._collect_resource_grains(fixture, {"vm": ["a", "b"]}) == {
        "vm:a": {"id": "a", "os": "FreeBSD"},
        "vm:b": {"id": "b", "os": "FreeBSD"},
    }
    assert context.get() == {}


def test_registration_owner_and_targeting(options, reference, compare):
    registry = get_registry(options)
    registry.register_minion("fixture", {"vm": ["old"], "disk": ["a"]})
    registry.register_minion_chunk("fixture", {"vm": ["b"]}, True, "vm", 1)
    assert registry.has_srn("vm", "old")
    get_registry(options).register_minion_chunk(
        "fixture", {"vm": ["a"]}, False, "vm", 0
    )
    ids = registry.get_resource_ids_by_type("vm")
    assert (sorted(ids) if reference else ids) == ["a", "b"], ids
    compare({"inventory": sorted(ids)})
    assert registry.get_managing_minions_for_srn("vm", "a") == ["fixture"]
    matcher = salt.utils.minions.CkMinions(options)
    assert sorted(matcher.check_minions("T@vm", "compound")["minions"]) == ["a", "b"]
    assert sorted(registry.resolve_bare_resource_id("a")) == [
        ("disk", "a"),
        ("vm", "a"),
    ]
    registry.register_minion("fixture", {})
    assert not registry.has_srn("vm", "a")


def test_entry_point_overlay_and_concurrent_context(
    extension_package, tmp_path, compare
):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier

    opts = salt.config.minion_config(str(tmp_path / "minion"))
    opts.update(cachedir=str(tmp_path), root_dir=str(tmp_path), grains={"id": "owner"})
    host = extension_package / "modules"
    host.mkdir()
    (host / "identity.py").write_text('def read(): return __grains__["id"]\n')
    overlay = extension_package / "resources" / "policy" / "modules"
    overlay.mkdir(parents=True)
    (overlay / "identity.py").write_text(
        '__func_alias__ = {"read_": "read"}\n'
        'def read_(): return [__minion__["identity.read"](), __resource__["id"]]\n'
        "def nested(wait):\n"
        '    before = __salt__["identity.read"]()\n'
        "    wait()\n"
        '    return before, __salt__["identity.read"]()\n'
    )
    owner = salt.loader.minion_mods(opts, loaded_base_name="contract.owner")
    assert owner["identity.read"]() == "owner"
    policy = salt.loader.resource_modules(
        opts, "policy", minion_mods=owner, loaded_base_name="contract.policy"
    )
    other = salt.loader.resource_modules(
        opts, "other", minion_mods=owner, loaded_base_name="contract.other"
    )
    assert "identity.read" not in other
    assert "cmd.run" not in policy
    assert "identity.nested" not in owner
    nested = policy["identity.nested"]
    barrier = Barrier(2, timeout=10)
    context = salt.loader.context.resource_ctxvar

    def inspect_resource(name):
        assert context.get() == {}
        token = context.set({"id": name})
        try:
            before, after = nested(barrier.wait)
            assert before == after == ["owner", name]
            return after
        finally:
            context.reset(token)
            assert context.get() == {}

    with ThreadPoolExecutor(2) as pool:
        values = list(pool.map(inspect_resource, ("first", "second")))
    assert context.get() == {}
    compare({"nested": values})


def test_refresh_one_owner_preserves_other_types(options, compare):
    registry = get_registry(options)
    registry.register_minion("one", {"policy": ["shared", "obsolete"]})
    registry.register_minion("two", {"host": ["shared"], "policy": ["kept"]})
    try:
        assert sorted(registry.resolve_bare_resource_id("shared")) == [
            ("host", "shared"),
            ("policy", "shared"),
        ]
        registry.register_minion("one", {"policy": ["replacement"]})
        refreshed = get_registry(options)
        assert not refreshed.has_srn("policy", "obsolete")
        assert not refreshed.has_srn("policy", "shared")
        assert refreshed.resolve_bare_resource_id("shared") == [("host", "shared")]
        owners = [
            refreshed.get_managing_minions_for_srn(kind, name)
            for kind, name in (
                ("policy", "replacement"),
                ("host", "shared"),
                ("policy", "kept"),
            )
        ]
        assert owners == [["one"], ["two"], ["two"]]
        compare({"owners": owners})
    finally:
        for owner in ("one", "two"):
            registry.register_minion(owner, {})


def test_remote_resource_owners_and_refresh(
    root, call, options, client, wait_for, compare, reference
):
    registry = get_registry(options)
    paths = {name: root / name / "inventory" for name in ("one", "two")}

    def refresh(name, resource):
        paths[name].write_text(resource)
        assert call(name, "saltutil.refresh_resources") == {name: True}

    def dispatch(resource, fun="identity.identity"):
        return client.cmd(f"T@fixture:{resource}", fun, tgt_type="compound", timeout=20)

    try:
        refresh("one", "left")
        refresh("two", "right")
        for name, resource in (("one", "left"), ("two", "right")):
            wait_for(
                lambda resource=resource, name=name: (
                    registry.get_managing_minions_for_srn("fixture", resource) == [name]
                )
            )
        left = dispatch("left")
        right = dispatch("right")
        assert left == {"left": ["left", "one"]}, left
        assert right == {"right": ["right", "two"]}, right
        if not reference:
            # Pinned Salt fails this nested call with an undefined __minion__.
            assert dispatch("left", "identity.read") == left
            assert dispatch("right", "identity.read") == right
        refresh("one", "next")
        wait_for(
            lambda: (
                not registry.has_srn("fixture", "left")
                and registry.has_srn("fixture", "next")
            )
        )
        assert dispatch("next") == {"next": ["next", "one"]}
        assert dispatch("right") == right
        compare({"first": left, "second": right})
    finally:
        for name in paths:
            refresh(name, "")
        wait_for(lambda: not registry.get_resource_ids_by_type("fixture"))
