from concurrent.futures import ThreadPoolExecutor

import pytest

import salt.client

pytestmark = pytest.mark.differential


def test_virtual_and_function_alias(call):
    assert call("one", "sample_alias.read") == {"one": "Debian"}


def test_concurrent_nested_dispatch_and_targeted_refresh(
    options, call, wait_for, states, compare
):
    synced = states / "_modules"
    (synced / "probe.py").write_text(
        'def lookup(): return [__grains__["id"], __salt__["sample_alias.read"](), 1]\n'
    )
    # Establish fileserver visibility before the two workers sync concurrently.
    # This also initializes the roots list directory on a cold master.
    listing = call("one", "cp.list_master", prefix="_modules/")
    assert "_modules/probe.py" in listing["one"], listing
    synced_modules = call("*", "saltutil.sync_modules", refresh=True)
    assert set(synced_modules) == {"one", "two"}, synced_modules
    assert all("modules.probe" in modules for modules in synced_modules.values()), (
        synced_modules
    )
    wait_for(lambda: call("one", "probe.lookup") == {"one": ["one", "Debian", 1]})

    def lookup(name):
        with salt.client.LocalClient(mopts=options.copy()) as client:
            return client.cmd(name, "probe.lookup", timeout=30)

    with ThreadPoolExecutor(2) as pool:
        results = list(pool.map(lookup, ("one", "two")))
    assert results == [{"one": ["one", "Debian", 1]}, {"two": ["two", "Debian", 1]}], (
        results
    )
    compare({"concurrent": results})
    (synced / "probe.py").write_text(
        'def lookup(): return [__grains__["id"], __salt__["sample_alias.read"](), 22]\n'
    )
    assert call("one", "saltutil.sync_modules", refresh=True)
    wait_for(lambda: lookup("one") == {"one": ["one", "Debian", 22]})
    assert lookup("two") == results[1]
