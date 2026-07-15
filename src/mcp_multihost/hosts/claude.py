"""Claude adapter — claude.ai web + desktop deep links, custom-connector setup steps."""
from __future__ import annotations

from .base import HostAdapter, SetupStep, quote


class ClaudeAdapter(HostAdapter):
    key = "claude"
    display_name = "Claude"
    aliases = ("claude", "anthropic")
    supports_widgets = False

    def prompt_link(self, prompt: str) -> str | None:
        return "https://claude.ai/new?q=" + quote(prompt)

    def desktop_link(self, web_url: str) -> str | None:
        if not web_url.startswith("https://claude.ai"):
            return None
        return web_url.replace("https://claude.ai", "claude://claude.ai", 1)

    def connector_setup(self, *, server_url: str, server_name: str) -> list[SetupStep]:
        return [
            SetupStep(
                title=f"Add the {server_name} connector",
                body_md=(
                    "In Claude, open **Settings → Connectors → Add custom connector** "
                    f"and paste this remote MCP server URL:\n\n```\n{server_url}\n```"
                ),
            ),
            SetupStep(
                title="Approve access",
                body_md=(
                    "If the server uses OAuth, Claude opens its sign-in page and asks "
                    "you to approve access. This links the connector to your account."
                ),
            ),
            SetupStep(
                title="Use it in any chat",
                body_md=(
                    f"Mention {server_name} in a message, or just ask for something the "
                    "server provides — Claude picks the tools up automatically."
                ),
            ),
        ]
