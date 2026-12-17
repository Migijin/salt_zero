"""
Master presence, connection and regular expression caches
"""

import logging
import os
import re
import shutil
import time

import salt.payload
import salt.utils.atomicfile
import salt.utils.files
import salt.utils.msgpack
import salt.utils.path
import salt.version
from salt.utils.zeromq import zmq

log = logging.getLogger(__name__)


def load_presence(cachedir: str) -> set:
    """Recover connected minions for up to an hour after a restart."""
    try:
        with salt.utils.files.fopen(os.path.join(cachedir, "presence-data"), "rb") as fp:
            modified = os.fstat(fp.fileno()).st_mtime
            cache = salt.utils.msgpack.load(fp, raw=False)
    except FileNotFoundError:
        return set()
    except (salt.utils.msgpack.exceptions.UnpackException, ValueError):
        log.debug("Ignoring unreadable presence cache")
        return set()

    # Older files stored the list directly under 'present' and used mtime.
    if not isinstance(cache, dict):
        return set()
    data = cache.get("CacheDisk_data", cache)
    times = cache.get("CacheDisk_cachetime", {"present": modified})
    if not isinstance(times, dict) or not isinstance(data, dict):
        return set()
    saved = times.get("present")
    present = data.get("present")
    if not isinstance(saved, (float, int)) or time.time() - saved > 3600:
        return set()
    if not isinstance(present, list) or not all(isinstance(m, str) for m in present):
        return set()
    return set(present)


def save_presence(cachedir: str, present) -> None:
    """Atomically replace the presence list in the existing on-disk format."""
    cache = {
        "CacheDisk_data": {"present": list(present)},
        "CacheDisk_cachetime": {"present": time.time()},
    }
    path = os.path.join(cachedir, "presence-data")
    with salt.utils.atomicfile.atomic_open(path, "wb+") as fp:
        salt.utils.msgpack.dump(cache, fp)


class CacheCli:
    """
    Connection client for the ConCache. Should be used by all
    components that need the list of currently connected minions
    """

    def __init__(self, opts):
        """
        Sets up the zmq-connection to the ConCache
        """
        self.opts = opts
        self.cache_sock = os.path.join(self.opts["sock_dir"], "con_cache.ipc")
        self.cache_upd_sock = os.path.join(self.opts["sock_dir"], "con_upd.ipc")

        context = zmq.Context()

        # the socket for talking to the cache
        self.creq_out = context.socket(zmq.REQ)
        self.creq_out.setsockopt(zmq.LINGER, 100)
        self.creq_out.connect("ipc://" + self.cache_sock)

        # the socket for sending updates to the cache
        self.cupd_out = context.socket(zmq.PUB)
        self.cupd_out.setsockopt(zmq.LINGER, 1)
        self.cupd_out.connect("ipc://" + self.cache_upd_sock)

    def put_cache(self, minions):
        """
        published the given minions to the ConCache
        """
        self.cupd_out.send(salt.payload.dumps(minions), track=False)

    def get_cached(self):
        """
        queries the ConCache for a list of currently connected minions
        """
        msg = salt.payload.dumps("minions")
        self.creq_out.send(msg, track=False)
        min_list = salt.payload.loads(self.creq_out.recv())
        return min_list


class CacheRegex:
    """
    Create a regular expression object cache for the most frequently
    used patterns to minimize compilation of the same patterns over
    and over again
    """

    def __init__(
        self, prepend="", append="", size=1000, keep_fraction=0.8, max_age=3600
    ):
        self.prepend = prepend
        self.append = append
        self.size = size
        self.clear_size = int(size - size * (keep_fraction))
        if self.clear_size >= size:
            self.clear_size = int(size / 2) + 1
            self.clear_size = min(self.clear_size, size)
        self.max_age = max_age
        self.cache = {}
        self.timestamp = time.time()

    def clear(self):
        """
        Clear the cache
        """
        self.cache.clear()

    def sweep(self):
        """
        Sweep the cache and remove the outdated or least frequently
        used entries
        """
        if self.max_age < time.time() - self.timestamp:
            self.clear()
            self.timestamp = time.time()
        else:
            patterns = list(self.cache.values())
            patterns.sort(key=lambda x: x[0])
            for idx in range(self.clear_size):
                del self.cache[patterns[idx][2]]

    def get(self, pattern):
        """
        Get a compiled regular expression object based on pattern and
        cache it when it is not in the cache already
        """
        try:
            self.cache[pattern][0] += 1
            return self.cache[pattern][1]
        except KeyError:
            pass
        if len(self.cache) > self.size:
            self.sweep()
        regex = re.compile(f"{self.prepend}{pattern}{self.append}")
        self.cache[pattern] = [1, regex, pattern, time.time()]
        return regex


def verify_cache_version(cache_path):
    """
    Check that the cached version matches the Salt version.
    If the cached version does not match the Salt version, wipe the cache.

    :return: ``True`` if cache version matches, otherwise ``False``
    """
    if not os.path.isdir(cache_path):
        os.makedirs(cache_path)
    with salt.utils.files.fopen(
        salt.utils.path.join(cache_path, "cache_version"), "a+"
    ) as file:
        file.seek(0)
        data = "\n".join(file.readlines())
        if data != salt.version.__version__:
            log.debug("Cache version mismatch clearing: %s", repr(cache_path))
            file.truncate(0)
            file.write(salt.version.__version__)
            for item in os.listdir(cache_path):
                if item != "cache_version":
                    item_path = salt.utils.path.join(cache_path, item)
                    if os.path.isfile(item_path):
                        os.remove(item_path)
                    else:
                        shutil.rmtree(item_path)
            return False
        return True
