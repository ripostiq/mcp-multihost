"""Resolve the active host from a live MCP request.

MCP clients identify themselves in the ``initialize`` handshake via
``clientInfo.name`` ("Claude", "chatgpt", "mcp-inspector", ...). This module digs
that name out of common server-framework contexts so tools can tailor their output
to whichever host is on the other end.
"""
from __future__ import annotations

from typing import Any

from .hosts.base import HostAdapter
from .registry import detect


def client_name_from_context(ctx: Any) -> str | None:
    """Best-effort extraction of the MCP client name from a request context.

    Works with FastMCP's ``Context`` (``ctx.session.client_params.clientInfo.name``)
    and with the low-level ``mcp`` SDK's ``RequestContext``. Returns ``None`` when the
    context doesn't carry client info (e.g. before initialization), so detection falls
    back to the generic adapter rather than raising mid-request.
    """
    session = getattr(ctx, "session", ctx)
    params = getattr(session, "client_params", None)
    info = getattr(params, "clientInfo", None) or getattr(params, "client_info", None)
    name = getattr(info, "name", None)
    return name if isinstance(name, str) and name else None


def host_from_context(ctx: Any) -> HostAdapter:
    """The active host adapter for a live MCP request (generic when unknown)."""
    return detect(client_name_from_context(ctx))
