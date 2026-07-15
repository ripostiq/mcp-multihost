# mcp-multihost

**One MCP server, every AI host.** Host adapters for [Model Context Protocol](https://modelcontextprotocol.io) servers, so a single connector serves Claude, ChatGPT, and any generic MCP client — with zero `if claude / elif chatgpt` branching in your code.

This is the open-sourced host-adapter layer powering [Ripostiq](https://ripostiq.com), a course platform that runs entirely inside AI chat apps over MCP. The full platform is a private commercial codebase; this library is the reusable infrastructure underneath it.

## The problem

A remote MCP server that targets more than one AI host quickly accumulates client-specific logic:

- **Deep links** differ (`claude.ai/new?q=…` vs `chatgpt.com/?q=…` vs nothing at all).
- **Connector setup flows** differ (Claude: Settings → Connectors; ChatGPT: Developer Mode → Apps & Connectors; IDE clients: JSON config).
- **Capabilities** differ (ChatGPT renders Apps-SDK widgets; most clients don't).
- **Detection** — a live MCP request tells you who's calling only via `clientInfo.name` from the `initialize` handshake, in inconsistent naming.

The naive fix is conditional branches scattered across every tool and web page. This library replaces them with one adapter class per host and two lookup functions.

## Install

```bash
uv add mcp-multihost        # or: pip install mcp-multihost
```

Zero runtime dependencies. The bundled demo server needs the `demo` extra (`uv sync --extra demo`).

## Usage

**Detect the live host inside an MCP tool** (FastMCP shown; any context with MCP `clientInfo` works):

```python
from fastmcp import Context, FastMCP
from mcp_multihost import host_from_context

mcp = FastMCP("My Server")

@mcp.tool
def get_started(ctx: Context) -> str:
    host = host_from_context(ctx)          # ClaudeAdapter | ChatGPTAdapter | GenericAdapter
    steps = host.connector_setup(server_url="https://my.app/mcp", server_name="My Server")
    return "\n\n".join(f"### {s.title}\n{s.body_md}" for s in steps)
```

**Enumerate hosts on a landing page** (one “get started” tab per host):

```python
from mcp_multihost import all_hosts

for host in all_hosts():
    render_tab(host.display_name, host.connector_setup(server_url=URL, server_name=NAME))
```

**Deep-link users back into a chat with a prefilled prompt:**

```python
from mcp_multihost import get

link = get("claude").prompt_link("Continue where I left off in My Server.")
# https://claude.ai/new?q=Continue%20where%20I%20left%20off%20in%20My%20Server.
desktop = get("claude").desktop_link(link)   # claude://claude.ai/new?q=…
```

**Add your own host** (or override the copy of a built-in):

```python
from mcp_multihost import HostAdapter, register

class GeminiAdapter(HostAdapter):
    key = "gemini"
    display_name = "Gemini"
    aliases = ("gemini", "google")

register(GeminiAdapter())
```

## Architecture

```mermaid
flowchart LR
    subgraph clients [AI hosts]
        C[Claude] --> S
        G[ChatGPT] --> S
        O[Any MCP client] --> S
    end
    S[Your MCP server] --> D{"detect(clientInfo.name)"}
    D --> CA[ClaudeAdapter]
    D --> GA[ChatGPTAdapter]
    D --> XA[GenericAdapter fallback]
    CA & GA & XA --> T[Host-tailored links, setup steps, capabilities]
```

- `hosts/base.py` — the `HostAdapter` interface: aliases for detection, deep-link methods (return `None` when a host lacks the affordance), renderer-agnostic Markdown setup steps, capability flags.
- `hosts/{claude,chatgpt,generic}.py` — one small class per host; all host quirks live here.
- `registry.py` — ordered registry: `all_hosts()` for UIs, `detect()` for runtime, `register()` for extension. Unknown clients always resolve to the generic fallback, never `None`.
- `context.py` — pulls `clientInfo.name` out of FastMCP / low-level MCP SDK request contexts defensively.

## Host support

| Host    | Detection aliases     | Prompt deep link | Desktop URI | Widgets |
| ------- | --------------------- | ---------------- | ----------- | ------- |
| Claude  | `claude`, `anthropic` | ✅               | ✅          | —       |
| ChatGPT | `chatgpt`, `openai`   | ✅               | —           | ✅      |
| Generic | (fallback)            | —                | —           | —       |

## Demo

[`examples/reading_list.py`](examples/reading_list.py) is a complete host-aware MCP server — a reading list whose `get_started` and `share_link` tools tailor themselves to whichever client is connected:

```bash
uv sync --extra demo
uv run fastmcp run examples/reading_list.py
```

## Development

```bash
uv sync --dev
uv run pytest
```

## License

MIT
