"""Candidate-specific Phase 1D module, serialization and cache contracts."""

import logging
import pickle

import pytest

import salt._logging
import salt.acl
import salt.loader
import salt.pillar
import salt.utils.cache
import salt.utils.msgpack
from salt.utils.optsdict import OptsDict


@pytest.mark.parametrize(
    ("module", "cls"),
    [
        pytest.param(salt.acl, salt.acl.ClientACL, id="acl"),
        pytest.param(salt.pillar, salt.pillar.Pillar, id="pillar"),
    ],
)
def test_flat_module_keeps_pickle_identity(module, cls):
    assert not hasattr(module, "__path__")
    assert pickle.loads(pickle.dumps(cls)) is cls


def test_log_record_pickle():
    record = salt._logging.SaltLogRecord(
        "fixture", logging.INFO, __file__, 1, "value %s", ("ok",), None
    )
    assert pickle.loads(pickle.dumps(record)).getMessage() == "value ok"


def test_presence_formats_and_expiry(tmp_path, monkeypatch):
    assert salt.utils.cache.load_presence(tmp_path) == set()
    (tmp_path / "presence-data").write_bytes(
        salt.utils.msgpack.dumps({"present": ["one"]})
    )
    assert salt.utils.cache.load_presence(tmp_path) == {"one"}
    with monkeypatch.context() as clock:
        clock.setattr(salt.utils.cache.time, "time", lambda: 1)
        salt.utils.cache.save_presence(tmp_path, {"one"})
    assert salt.utils.cache.load_presence(tmp_path) == set()
    salt.utils.cache.save_presence(tmp_path, {"two"})
    assert salt.utils.cache.load_presence(tmp_path) == {"two"}


def test_child_options_isolated_after_pickle():
    parent = OptsDict.from_dict({"grains": {"os": "Debian"}}, False, "parent")
    child = OptsDict.from_parent(parent)
    child["grains"]["os"] = "Ubuntu"
    assert parent["grains"]["os"] == "Debian"
    restored = pickle.loads(pickle.dumps(child))
    assert restored["grains"]["os"] == "Ubuntu"


def test_external_pillar_discovery(tmp_path, options):
    pillar_dir = tmp_path / "pillar"
    pillar_dir.mkdir()
    (pillar_dir / "fixture.py").write_text(
        'def ext_pillar(minion_id, pillar): return {"owner": minion_id}\n'
    )
    external = salt.loader.pillars({**options, "extension_modules": str(tmp_path)}, {})
    assert external["fixture"]("one", {}) == {"owner": "one"}
