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
