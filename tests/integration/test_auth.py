import os
import secrets
import sys
import time
from pathlib import Path

import pytest

import salt.auth
import salt.auth.pam
import salt.exceptions
import salt.utils.minions


@pytest.mark.differential
def test_pending_minion_excluded_before_key_acceptance(call):
    assert call("*", "test.ping") == {"one": True, "two": True}


@pytest.mark.differential
def test_compound_target(call, client):
    assert client.cmd(
        "G@os:Debian and one", "test.ping", tgt_type="compound", timeout=30
    ) == {"one": True}


@pytest.fixture
def pam_secret():
    token = secrets.token_hex()
    path = Path("/tmp/contract-token")
    with path.open("x") as stream:
        os.fchmod(stream.fileno(), 0o600)
        stream.write(token)
    try:
        yield token
    finally:
        path.unlink()


@pytest.mark.differential
def test_pam_accepts_only_matching_token(monkeypatch, pam_secret):
    token = pam_secret
    monkeypatch.setenv("PYTHONPATH", os.pathsep.join(sys.path))
    monkeypatch.setattr(
        salt.auth.pam,
        "__opts__",
        {"auth.pam.service": "contract", "auth.pam.python": sys.executable},
        raising=False,
    )
    # Keep credential arguments out of pytest's assertion diagnostics.
    accepted = salt.auth.pam.auth("nobody", token)
    wrong_accepted = salt.auth.pam.auth("nobody", token + "wrong")
    assert accepted
    assert not wrong_accepted


@pytest.mark.differential
def test_external_pam_group_and_target_acl(call, client, pam_secret):
    def publish(target, function, password):
        return client.cmd(
            target,
            function,
            eauth="pam",
            username="nobody",
            password=password,
            timeout=30,
        )

    accepted = publish("one", "test.ping", pam_secret)
    assert accepted == {"one": True}
    with pytest.raises(salt.exceptions.AuthenticationError):
        publish("one", "test.ping", pam_secret + "wrong")
    with pytest.raises(salt.exceptions.AuthorizationError):
        publish("two", "test.ping", pam_secret)
    with pytest.raises(salt.exceptions.AuthorizationError):
        publish("one", "test.version", pam_secret)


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
        valid = auth.authenticate_token({"token": token})
        assert valid == record
        auth.cache.store("tokens", token, {**record, "expire": 1})
        expired = auth.authenticate_token({"token": token})
        retained = token in auth.list_tokens()
        assert not expired
        assert not retained


@pytest.mark.differential
@pytest.mark.parametrize(
    "target",
    ["P@os:^Debian$ and not two", "G@os:Debian and not ( two or missing )"],
    ids=["grain-regex", "negative-group"],
)
def test_negative_compound_target(target, call, client):
    assert client.cmd(target, "test.ping", tgt_type="compound", timeout=30) == {
        "one": True
    }


@pytest.mark.differential
def test_master_denies_expired_token(call, client, options, pam_secret, monkeypatch):
    # Mint through the real PAM verifier. Advance just the stored credential's
    # deadline so neither interpreter needs a wall-clock sleep.
    monkeypatch.setenv("PYTHONPATH", os.pathsep.join(sys.path))
    with salt.auth.LoadAuth(options.copy()) as auth:
        record = auth.mk_token(
            {"eauth": "pam", "username": "nobody", "password": pam_secret}
        )
        token = record["token"]
        try:
            accepted = client.cmd("one", "test.ping", token=token, timeout=30)
            assert accepted == {"one": True}
            with pytest.raises(salt.exceptions.AuthorizationError):
                client.cmd("two", "test.ping", token=token, timeout=30)
            auth.cache.store("tokens", token, dict(record, expire=1), expires=60)
            with pytest.raises(salt.exceptions.AuthenticationError):
                client.cmd("one", "test.ping", token=token, timeout=30)
            retained = token in auth.list_tokens()
            assert not retained
        finally:
            auth.rm_token(token)
