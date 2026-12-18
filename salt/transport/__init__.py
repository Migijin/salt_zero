"""
Encapsulate the different transports available to Salt.
"""

from salt.transport.base import (
    TRANSPORTS,
    ipc_publish_client,
    ipc_publish_server,
    publish_client,
    publish_server,
    request_client,
    request_server,
)

__all__ = (
    "TRANSPORTS",
    "ipc_publish_client",
    "ipc_publish_server",
    "publish_client",
    "publish_server",
    "request_client",
    "request_server",
)
