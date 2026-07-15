"""mcp-multihost — one MCP server, every AI host.

Host adapters encapsulate what's client-specific about Claude, ChatGPT, and generic
MCP clients (deep links, connector setup steps, feature flags) so a connector's code
never branches on "which client is this?".
"""
from .context import client_name_from_context, host_from_context
from .hosts.base import HostAdapter, SetupStep
from .registry import all_hosts, detect, get, register

__version__ = "0.1.0"

__all__ = [
    "HostAdapter",
    "SetupStep",
    "all_hosts",
    "client_name_from_context",
    "detect",
    "get",
    "host_from_context",
    "register",
]
