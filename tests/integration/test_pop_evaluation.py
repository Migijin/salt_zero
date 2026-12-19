"""Z07 observations of the unmodified import, including gaps, not native requirements."""

import asyncio
import inspect
import sys
from pathlib import Path

import pytest

import salt.config
import salt.loader


@pytest.fixture
def hub(tmp_path, monkeypatch):
    monkeypatch.setenv("PNS_DEBUG", "1")
    monkeypatch.syspath_prepend("/pop-src")
    import pns

    assert Path(pns.__file__).resolve() == Path("/pop-src/pns/__init__.py")
    # Restrict dyne scanning and config-driven imports to our fixture.
    package = tmp_path / "extension"
    package.mkdir()
    (package / "config.yaml").write_text("dyne: {mod: [modules]}\n")
    (package / "modules").mkdir()
    with monkeypatch.context() as scan:
        scan.setattr(sys, "path", [str(tmp_path)])
        instance = pns.Hub()
    assert instance._dynamic.dyne.mod.paths == [package / "modules"]
    yield instance
    prefix = str(tmp_path).strip("/").replace("/", ".") + "."
    for key in list(sys.modules):
        if key.startswith((prefix, "evaluation.plugins.")):
            del sys.modules[key]


@pytest.fixture
def modules(hub):
    return hub._dynamic.dyne.mod.paths[0]


@pytest.mark.parametrize(
    "virtual", [True, "selected", False], ids=["enabled", "rename", "disabled"]
)
def test_provider_selection(hub, modules, tmp_path, virtual):
    (modules / "probe.py").write_text(
        '__virtualname__ = "selected"\n'
        '__load__ = ["read_"]\n'
        '__func_alias__ = {"read_": "read"}\n'
        f"def __virtual__(*args): return {virtual!r}\n"
        "def read_(*args): return len(args)\n"
        "def hidden(*args): return False\n"
    )
    opts = salt.config.minion_config(str(tmp_path / "missing"))
    opts.update(
        module_dirs=[str(modules)], cachedir=str(tmp_path), grains={"id": "one"}
    )
    funcs = salt.loader.minion_mods(opts, loaded_base_name="evaluation.plugins")
    assert ("selected.read" in funcs) == bool(virtual)
    raw = salt.loader.raw_mod(
        opts, "probe", funcs, loaded_base_name="evaluation.plugins.raw"
    )
    assert raw["probe.read"]() == 0
    if virtual:
        assert funcs["selected.read"]() == 0
        assert "selected.hidden" not in funcs

    async def probe():
        sub = await hub.add_sub("mod", locations=[modules])
        await sub._load_all(hard_fail=True)
        assert ("selected" in list(sub)) == (virtual is True)
        if virtual is True:
            assert sub.selected.read() == 1
            assert set(sub.selected._func) == {"read"}

    asyncio.run(probe())


def test_composition_precedence_and_stale_reload(hub, modules):
    other = modules.parent / "alternate"
    other.mkdir()
    (other / "common.py").write_text("def origin(hub): return 1\n")
    (modules / "common.py").write_text(
        "def origin(hub): return 2\ndef extra(hub): return 3\n"
    )
    path = modules / "later.py"
    path.write_text("def version(hub): return 4\n")

    async def probe():
        sub = await hub.add_sub("mod", locations=[modules, other])
        assert await hub.add_sub("mod", locations=[other]) is None
        with pytest.raises(AttributeError, match="later"):
            await sub._load_mod("later")
        await sub._load_all(hard_fail=True)
        assert (sub.common.origin(), sub.common.extra()) == (1, 3)
        assert sub.later.version() == 4
        path.write_text("def version(hub): return 555\n")
        pop = await hub.add_sub("pop", locations=["/pop-src/_pop"])
        await pop._load_mod("sub")
        assert await hub.pop.sub.reload("mod") is True
        assert hub.mod is not sub
        assert hub.mod.later.version() == 4

    asyncio.run(probe())


@pytest.mark.parametrize("lazy", [False, True], ids=["awaited", "attribute"])
def test_initialization_loop(hub, modules, lazy):
    (modules / "probe.py").write_text(
        "async def __init__(hub): hub.LOOP = hub.lib.asyncio.get_running_loop()\n"
        "async def check(hub): return hub.LOOP is hub.lib.asyncio.get_running_loop()\n"
    )

    async def probe():
        assert hub.lib._nest is sys.modules
        sub = await hub.add_sub("mod", locations=[modules])
        if not lazy:
            await sub._load_all(hard_fail=True)
        assert await sub.probe.check() is not lazy
        assert hub.LOOP.is_closed() is lazy

    asyncio.run(probe())


@pytest.mark.parametrize("parameter", ["value", "wrong"])
def test_contract(hub, modules, parameter):
    contracts = modules / "contract"
    contracts.mkdir()
    (contracts / "probe.py").write_text(
        "async def sig_read(hub, value): pass\n"
        "async def post_read(hub, ctx): return ctx.return_value + 1\n"
    )
    (modules / "probe.py").write_text(
        f"async def read(hub, {parameter}): return {parameter}\n"
    )

    async def probe():
        sub = await hub.add_sub("mod", locations=[modules])
        await sub._load_all(hard_fail=True)
        read = sub.probe.read
        assert await read(3) == 4
        assert str(inspect.signature(read)) == "(*args, **kwargs)"
        # Both wrappers look alike. Comparing the underlying functions finds the mismatch.
        import pns.verify

        errors = pns.verify.sig(read.func, sub.contract.probe.sig_read.func)
        if parameter == "wrong":
            assert any("correct name" in error for error in errors)
        else:
            assert errors == []

    asyncio.run(probe())


def test_nested_call_stack_and_shared_resource_data(hub, modules):
    (modules / "probe.py").write_text(
        "async def outer(hub, owner, barrier):\n"
        "    frame = hub._last_call\n"
        "    hub.RESOURCE = owner\n"
        "    result = await hub.mod.probe.inner(barrier)\n"
        "    return result, frame is hub._last_call\n"
        "async def inner(hub, barrier):\n"
        "    frame = hub._last_call\n"
        "    await barrier.wait()\n"
        "    return hub.RESOURCE, frame is hub._last_call\n"
    )

    async def probe():
        sub = await hub.add_sub("mod", locations=[modules])
        await sub._load_all(hard_fail=True)
        barrier = asyncio.Barrier(2)
        results = await asyncio.wait_for(
            asyncio.gather(
                sub.probe.outer("one", barrier), sub.probe.outer("two", barrier)
            ),
            timeout=5,
        )
        assert results[0] == results[1]
        assert results[0] in [((owner, True), True) for owner in ("one", "two")]
        assert hub._last_call is None

    asyncio.run(probe())


def test_load_failures_and_partial_publication(hub, modules):
    (modules / "broken.py").write_text("raise ImportError('fixture dependency')\n")
    (modules / "partial.py").write_text(
        "async def __init__(hub): raise ValueError('not ready')\n"
        "async def read(hub): return 1\n"
    )

    async def probe():
        sub = await hub.add_sub("mod", locations=[modules])
        await sub._load_mod("broken")
        with pytest.raises(ImportError, match="fixture dependency"):
            _ = sub.broken
        # Provide the logging interface expected by CallStack on exception.
        log = await hub.add_sub("log", locations=[modules])
        (modules / "sink.py").write_text(
            "async def trace(hub, *args, **kwargs): pass\n"
        )
        await log._load_mod("sink")
        log.trace = log.sink.trace
        with pytest.raises(ValueError, match="not ready"):
            await sub._load_mod("partial")
        assert await sub.partial.read() == 1
        assert hub._last_call is None

    asyncio.run(probe())


def test_init_order_and_virtual_alias(hub, modules, tmp_path):
    (modules / "sequence.py").write_text(
        "events = []\n"
        '__virtual_aliases__ = ("alternate",)\n'
        'def __init__(context): events.append("init")\n'
        'def __virtual__(*args): events.append("virtual"); return True\n'
        "def order(*args): return tuple(events)\n"
    )
    opts = salt.config.minion_config(str(tmp_path / "missing"))
    opts.update(
        module_dirs=[str(modules)], cachedir=str(tmp_path), grains={"id": "one"}
    )
    funcs = salt.loader.minion_mods(opts, loaded_base_name="evaluation.plugins")
    assert funcs["sequence.order"]() == ("init", "virtual")
    assert funcs["alternate.order"]() == ("init", "virtual")

    async def probe():
        sub = await hub.add_sub("mod", locations=[modules])
        await sub._load_all(hard_fail=True)
        assert sub.sequence.order() == ("virtual", "init")
        assert "alternate" not in list(sub)

    asyncio.run(probe())
