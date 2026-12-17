import os
import secrets
import sys
import time
from pathlib import Path

import pytest

import salt.auth
import salt.auth.pam
import salt.utils.minions


@pytest.mark.differential
def test_pending_minion_excluded_before_key_acceptance(call):
    assert call("*", "test.ping") == {"one": True, "two": True}


@pytest.mark.differential
def test_compound_target(call, client):
    assert client.cmd(
        "G@os:Debian and one", "test.ping", tgt_type="compound", timeout=30
    ) == {"one": True}


@pytest.mark.differential
def test_pam_accepts_only_matching_token(monkeypatch):
    token = secrets.token_hex()
    path = Path("/tmp/contract-token")
    with path.open("x") as stream:
        os.fchmod(stream.fileno(), 0o600)
        stream.write(token)
    try:
        monkeypatch.setenv("PYTHONPATH", os.pathsep.join(sys.path))
        monkeypatch.setattr(
            salt.auth.pam,
            "__opts__",
            {"auth.pam.service": "contract", "auth.pam.python": sys.executable},
            raising=False,
        )
        assert salt.auth.pam.auth("nobody", token)
        assert not salt.auth.pam.auth("nobody", token + "wrong")
    finally:
        path.unlink()


@pytest.mark.differential
def test_function_acl(options):
    matcher = salt.utils.minions.CkMinions(options)
    assert matcher.auth_check(["test.ping"], "test.ping", [], "one")
    assert not matcher.auth_check(["test.ping"], "cmd.run", ["true"], "one")


def test_expired_token_is_removed(options):
    with salt.auth.LoadAuth({**options, "external_auth": {"pam": {}}}) as auth:
        token = secrets.token_hex(32)
        record = {"eauth": "pam", "name": "fixture", "expire": time.time() + 60}
        auth.cache.store("tokens", token, record, expires=60)
        assert auth.authenticate_token({"token": token}) == record
        auth.cache.store("tokens", token, {**record, "expire": 1})
        assert not auth.authenticate_token({"token": token})
        assert token not in auth.list_tokens()
