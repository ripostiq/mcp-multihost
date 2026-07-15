"""ChatGPT adapter — chatgpt.com deep link, developer-mode connector setup, widgets."""
from __future__ import annotations

from .base import HostAdapter, SetupStep, quote


class ChatGPTAdapter(HostAdapter):
    key = "chatgpt"
    display_name = "ChatGPT"
    aliases = ("chatgpt", "openai")
    # ChatGPT renders Apps-SDK widgets returned by MCP tools.
    supports_widgets = True

    def prompt_link(self, prompt: str) -> str | None:
        return "https://chatgpt.com/?q=" + quote(prompt)

    # No desktop URI scheme for prefilled prompts.

    def connector_setup(self, *, server_url: str, server_name: str) -> list[SetupStep]:
        return [
            SetupStep(
                title="Turn on Developer Mode",
                body_md=(
                    "In ChatGPT, open **Settings → Apps & Connectors → Advanced "
                    "settings** and enable **Developer mode** (available on Plus, Pro, "
                    "Business, Enterprise & Edu plans, on the web)."
                ),
            ),
            SetupStep(
                title=f"Add the {server_name} connector",
                body_md=(
                    "Go to **Settings → Apps & Connectors → Create**, paste this remote "
                    "MCP server URL, and pick **OAuth** if the server requires sign-in:"
                    f"\n\n```\n{server_url}\n```"
                ),
            ),
            SetupStep(
                title="Enable it in a chat",
                body_md=(
                    f"In any conversation, enable the {server_name} connector from the "
                    "composer's tools menu, then ask away."
                ),
            ),
        ]
