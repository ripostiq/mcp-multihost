"""Host registry.

``all_hosts()`` — the ordered, named hosts to enumerate in UIs (tabs, buttons, docs).
``get(key)`` — an adapter by key, falling back to the generic adapter.
``detect(client_name)`` — the single active adapter for an MCP request, resolved from
the client name sent during MCP ``initialize``; unknown clients get the generic
fallback so callers never branch on ``None``.
``register(adapter)`` — add or override an adapter (e.g. for a new host, or to
customize setup copy for an existing one).
"""
from __future__ import annotations

from .hosts.base import HostAdapter
from .hosts.chatgpt import ChatGPTAdapter
from .hosts.claude import ClaudeAdapter
from .hosts.generic import GenericAdapter

_GENERIC = GenericAdapter()

# Order matters: it drives UI tab order and detect() precedence.
_ORDERED: list[HostAdapter] = [ClaudeAdapter(), ChatGPTAdapter()]
_BY_KEY: dict[str, HostAdapter] = {a.key: a for a in (*_ORDERED, _GENERIC)}


def all_hosts() -> tuple[HostAdapter, ...]:
    """Named hosts to enumerate in a UI (excludes the generic fallback)."""
    return tuple(_ORDERED)


def get(key: str) -> HostAdapter:
    return _BY_KEY.get(key, _GENERIC)


def detect(client_name: str | None) -> HostAdapter:
    """Resolve the active adapter for an MCP request from its client name."""
    for adapter in _ORDERED:
        if adapter.matches(client_name):
            return adapter
    return _GENERIC


def register(adapter: HostAdapter) -> None:
    """Add a new host adapter, or replace an existing one with the same key.

    Registered adapters take detection precedence over earlier ones so that a
    customized adapter wins over the built-in it replaces.
    """
    _ORDERED[:] = [a for a in _ORDERED if a.key != adapter.key]
    _ORDERED.insert(0, adapter)
    _BY_KEY[adapter.key] = adapter
