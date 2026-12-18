"""Sync master extensions from the base fileserver, respecting per-type filters."""

import salt.utils.extmods


def _sync(kind, saltenv, whitelist, blacklist):
    return salt.utils.extmods.sync(
        __opts__,
        kind,
        saltenv=saltenv,
        extmod_whitelist=whitelist,
        extmod_blacklist=blacklist,
    )[0]


def sync_all(saltenv="base", extmod_whitelist=None, extmod_blacklist=None):
    """Sync every supported master extension category."""
    return {
        kind: _sync(kind, saltenv, extmod_whitelist, extmod_blacklist)
        for kind in (
            "modules",
            "states",
            "grains",
            "renderers",
            "returners",
            "output",
            "runners",
            "wheel",
            "pillar",
            "utils",
            "cache",
            "fileserver",
            "serializers",
            "executors",
        )
    }


def sync_modules(saltenv="base", extmod_whitelist=None, extmod_blacklist=None):
    """Sync salt://_modules to the master."""
    return _sync("modules", saltenv, extmod_whitelist, extmod_blacklist)


def sync_states(saltenv="base", extmod_whitelist=None, extmod_blacklist=None):
    """Sync salt://_states to the master."""
    return _sync("states", saltenv, extmod_whitelist, extmod_blacklist)


def sync_grains(saltenv="base", extmod_whitelist=None, extmod_blacklist=None):
    """Sync salt://_grains to the master."""
    return _sync("grains", saltenv, extmod_whitelist, extmod_blacklist)


def sync_renderers(saltenv="base", extmod_whitelist=None, extmod_blacklist=None):
    """Sync salt://_renderers to the master."""
    return _sync("renderers", saltenv, extmod_whitelist, extmod_blacklist)


def sync_returners(saltenv="base", extmod_whitelist=None, extmod_blacklist=None):
    """Sync salt://_returners to the master."""
    return _sync("returners", saltenv, extmod_whitelist, extmod_blacklist)


def sync_output(saltenv="base", extmod_whitelist=None, extmod_blacklist=None):
    """Sync salt://_output to the master."""
    return _sync("output", saltenv, extmod_whitelist, extmod_blacklist)


def sync_runners(saltenv="base", extmod_whitelist=None, extmod_blacklist=None):
    """Sync salt://_runners to the master."""
    return _sync("runners", saltenv, extmod_whitelist, extmod_blacklist)


def sync_wheel(saltenv="base", extmod_whitelist=None, extmod_blacklist=None):
    """Sync salt://_wheel to the master."""
    return _sync("wheel", saltenv, extmod_whitelist, extmod_blacklist)


def sync_pillar(saltenv="base", extmod_whitelist=None, extmod_blacklist=None):
    """Sync salt://_pillar to the master."""
    return _sync("pillar", saltenv, extmod_whitelist, extmod_blacklist)


def sync_utils(saltenv="base", extmod_whitelist=None, extmod_blacklist=None):
    """Sync salt://_utils to the master."""
    return _sync("utils", saltenv, extmod_whitelist, extmod_blacklist)


def sync_cache(saltenv="base", extmod_whitelist=None, extmod_blacklist=None):
    """Sync salt://_cache to the master."""
    return _sync("cache", saltenv, extmod_whitelist, extmod_blacklist)


def sync_fileserver(saltenv="base", extmod_whitelist=None, extmod_blacklist=None):
    """Sync salt://_fileserver to the master."""
    return _sync("fileserver", saltenv, extmod_whitelist, extmod_blacklist)


def sync_serializers(saltenv="base", extmod_whitelist=None, extmod_blacklist=None):
    """Sync salt://_serializers to the master."""
    return _sync("serializers", saltenv, extmod_whitelist, extmod_blacklist)


def sync_executors(saltenv="base", extmod_whitelist=None, extmod_blacklist=None):
    """Sync salt://_executors to the master."""
    return _sync("executors", saltenv, extmod_whitelist, extmod_blacklist)
