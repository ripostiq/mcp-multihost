"""Fallback adapter for unknown MCP clients (IDEs, CLIs, custom agents)."""
from __future__ import annotations

from .base import HostAdapter


class GenericAdapter(HostAdapter):
    key = "generic"
    display_name = "your MCP client"
    aliases = ()
    supports_widgets = False

    # Inherits the base connector_setup: a single generic "add this MCP URL" step.
    # No deep links: there is no universal way to open an arbitrary client with a
    # prefilled prompt, so prompt_link/desktop_link stay None and callers skip them.
