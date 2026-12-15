"""Local master resource snapshots for T@ and bare resource targeting."""

import hashlib
import os
import time

from salt.cache import localfs

RESOURCE_GRAINS_BANK = "resource_grains"
_BANK = "resource_snapshots"


def parse_srn(expression):
    """
    Parse a ``T@`` pattern into its ``type`` and ``id`` components.

    A full Salt Resource Name (SRN) has the form ``<type>:<id>``. A bare
    expression contains only a type with no colon.

    ``parse_srn("vcf_host")``          -> ``{"type": "vcf_host", "id": None}``
    ``parse_srn("vcf_host:esxi-01")``  -> ``{"type": "vcf_host", "id": "esxi-01"}``

    :param str expression: A bare resource type or a full SRN.
    :rtype: dict
    """
    if not expression or not isinstance(expression, str):
        return {"type": None, "id": None}
    rtype, sep, rid = expression.partition(":")
    if not sep:
        return {"type": rtype or None, "id": None}
    return {"type": rtype or None, "id": rid or None}


def resource_index_srn_key(resource_type, resource_id):
    """
    Canonical composite key (``"<type>:<id>"``) for the primary ``by_id`` index.

    Composite keys are required because bare resource IDs are not unique
    across types (see commit ``b95bafd7627``).

    :param str resource_type: Resource type (e.g. ``"ssh"``).
    :param str resource_id: Bare resource ID (e.g. ``"web-01"``).
    :rtype: str
    """
    return f"{resource_type}:{resource_id}"


def get_registry(opts):
    return ResourceRegistry(opts)


class ResourceRegistry:
    """Scan small inventories on demand. Only the Debian master writes them."""

    def __init__(self, opts):
        self.directory = opts["cachedir"]

    def _rows(self):
        for key in localfs.list_(_BANK, self.directory):
            row = localfs.fetch(_BANK, key, self.directory)
            if row:
                yield row["owner"], row["resources"]

    def get_resources_for_minion(self, minion_id):
        key = hashlib.sha256(minion_id.encode()).hexdigest()
        row = localfs.fetch(_BANK, key, self.directory)
        return row.get("resources", {}) if row else {}

    def get_managing_minions_for_srn(self, resource_type, resource_id):
        return [
            owner
            for owner, resources in self._rows()
            if resource_id in resources.get(resource_type, ())
        ]

    def has_srn(self, resource_type, resource_id):
        return bool(self.get_managing_minions_for_srn(resource_type, resource_id))

    def resolve_bare_resource_id(self, resource_id):
        return sorted(
            {
                (kind, resource_id)
                for _, resources in self._rows()
                for kind, ids in resources.items()
                if resource_id in ids
            }
        )

    def get_resource_ids_by_type(self, resource_type):
        return sorted(
            {
                rid
                for _, resources in self._rows()
                for rid in resources.get(resource_type, ())
            }
        )

    def register_minion(self, minion_id, resources):
        return self.register_minion_chunk(minion_id, resources, True)

    def register_minion_chunk(
        self, minion_id, resources, chunk_final, chunk_scope=None, chunk_index=None
    ):
        import fcntl

        key = hashlib.sha256(minion_id.encode()).hexdigest()
        os.makedirs(self.directory, exist_ok=True)
        with open(os.path.join(self.directory, "resources.lock"), "a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            row = localfs.fetch(_BANK, key, self.directory) or {
                "owner": minion_id,
                "resources": {},
                "pending": {},
            }
            now = time.time()
            pending = row["pending"] = {
                k: v for k, v in row["pending"].items() if now - v["time"] < 300
            }
            scope = chunk_scope or "__all__"
            if chunk_final and chunk_index is None and not chunk_scope:
                pending.clear()
            window = pending.setdefault(scope, {"ids": [], "seen": [], "last": None})
            window["time"] = now
            incoming = {
                (kind, rid)
                for kind, ids in (resources or {}).items()
                for rid in ids or ()
            }
            current = {
                (kind, rid) for kind, ids in row["resources"].items() for rid in ids
            }
            current.update(incoming)
            committed = set(map(tuple, window["ids"])) | incoming
            window["ids"] = sorted(committed)
            seen = set(window["seen"])
            if chunk_index is not None:
                seen.add(chunk_index)
                window["seen"] = sorted(seen)
            if chunk_final:
                window["last"] = -1 if chunk_index is None else chunk_index
            last = window["last"]
            deleted = set()
            if last is not None and all(i in seen for i in range(last + 1)):
                deleted = {
                    item
                    for item in current - committed
                    if scope in ("__all__", item[0])
                }
                del pending[scope]
            row["resources"] = {}
            for kind, rid in sorted(current - deleted):
                row["resources"].setdefault(kind, []).append(rid)
            localfs.store(_BANK, key, row, self.directory)
            return len(incoming), len(deleted)
