import pytest
import salt.modules.kmod

import salt.config
import salt.utils.dateutils
import salt.utils.extmods
import salt.utils.path
import salt.utils.platform


@pytest.mark.parametrize(
    ("date", "expected"),
    [
        pytest.param("2002/12/25", "2002-12-25", id="slash"),
        pytest.param("2025-12-31T15:01:02", "2025-12-31", id="iso"),
    ],
)
def test_date_formats(date, expected):
    assert salt.utils.dateutils.strftime(date) == expected


def test_epoch():
    assert salt.utils.dateutils.date_cast("1040814000").timestamp() == 1040814000


@pytest.mark.parametrize(
    "setting",
    [
        {"file_roots": {"dev": ["/unused"]}},
        {"multimaster": True},
        {"master_tops": {"fixture": {}}},
        {"cluster_id": "demo"},
        {"beacons": {"demo": {}}},
        {"engines": ["demo"]},
        {"reactor": ["demo"]},
        {"order_masters": True},
        {"eauth_tokens.cache_driver": "rediscluster"},
        {"cache": "mmap_cache"},
        {"fileserver_backend": ["gitfs"]},
    ],
    ids=lambda setting: next(iter(setting)),
)
def test_unsupported_master_setting(tmp_path, setting):
    with pytest.raises(salt.exceptions.SaltConfigurationError):
        salt.config.apply_master_config({"root_dir": str(tmp_path), **setting})


def test_extension_sync_rejects_multiple_environments():
    with pytest.raises(salt.exceptions.SaltConfigurationError):
        salt.utils.extmods.sync({}, "modules", saltenv="base,dev")


@pytest.mark.parametrize(
    ("found", "expected"),
    [
        pytest.param(True, "/etc/modules-load.d/salt_managed.conf", id="modules-load"),
        pytest.param(False, "/etc/modules", id="legacy"),
    ],
)
def test_kmod_config(monkeypatch, found, expected):
    monkeypatch.setattr(salt.utils.path, "which", lambda name: name if found else None)
    assert salt.modules.kmod._get_modules_conf() == expected


@pytest.mark.parametrize(
    ("kernel", "distro", "role", "expected"),
    [
        ("Linux", "ubuntu", "master", "Ubuntu"),
        ("Linux", "raspbian", "minion", "Raspbian"),
        ("Darwin", "", "minion", "MacOS"),
        ("Windows", "", "minion", "Windows"),
    ],
)
def test_supported_platform(kernel, distro, role, expected):
    assert salt.utils.platform.native_os(kernel, distro, role) == expected


@pytest.mark.parametrize(
    ("kernel", "distro", "role"),
    [
        ("Linux", "fedora", "minion"),
        ("Windows", "", "master"),
        ("FreeBSD", "", "minion"),
        ("Darwin", "", "master"),
    ],
)
def test_unsupported_platform(kernel, distro, role):
    with pytest.raises(SystemExit, match="Unsupported"):
        salt.utils.platform.native_os(kernel, distro, role)
