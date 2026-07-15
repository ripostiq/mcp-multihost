"""Host adapter interface.

A `HostAdapter` encapsulates everything client-specific about how a user reaches your
MCP server from a given AI host (Claude, ChatGPT, a generic MCP client, ...): prompt
deep links, desktop-app URIs, connector setup instructions, and feature flags such as
widget support.

The point is to keep host-specific behavior in one class per host instead of
`if claude / elif chatgpt` branches scattered across your server and web pages.

Two consumption modes (see the registry in `registry.py`):

- Enumerate: a landing page or docs site renders one tab / button per host
  (``all_hosts()``).
- Detect: at MCP request time, resolve the single active host from the client name the
  MCP client sent during ``initialize`` (``detect()``), and tailor responses to it.
"""
from __future__ import annotations

import urllib.parse
from dataclasses import dataclass


@dataclass(frozen=True)
class SetupStep:
    """One step of a host's connector-setup walkthrough, as renderer-agnostic Markdown."""

    title: str
    body_md: str


class HostAdapter:
    """Base adapter. Concrete hosts override the class attributes and link methods.

    Link methods return ``None`` when the host doesn't support that affordance (e.g. a
    generic MCP client has no web deep link); callers skip rendering on ``None``.
    """

    key: str = "generic"
    display_name: str = "your MCP client"
    #: Lowercased substrings matched against the MCP ``clientInfo.name`` for detection.
    aliases: tuple[str, ...] = ()
    #: Whether the host can render embedded app widgets (e.g. OpenAI Apps SDK).
    supports_widgets: bool = False

    def matches(self, client_name: str | None) -> bool:
        name = (client_name or "").lower()
        return any(alias in name for alias in self.aliases)

    # ---- deep links (None when unsupported) ----

    def prompt_link(self, prompt: str) -> str | None:
        """A web URL that opens the host with `prompt` prefilled in a new chat."""
        return None

    def desktop_link(self, web_url: str) -> str | None:
        """Convert a web deep link into the host's desktop-app URI, if it has one."""
        return None

    # ---- connector setup ----

    def connector_setup(self, *, server_url: str, server_name: str) -> list[SetupStep]:
        """Host-specific steps to connect `server_name` running at `server_url`."""
        return [
            SetupStep(
                title=f"Add {server_name} to {self.display_name}",
                body_md=(
                    f"Add a remote MCP server with the URL `{server_url}` using your "
                    "client's MCP configuration."
                ),
            )
        ]


def quote(text: str, safe: str = "") -> str:
    """URL-encode a deep-link prompt."""
    return urllib.parse.quote(text, safe=safe)
