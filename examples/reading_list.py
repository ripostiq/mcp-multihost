"""Demo: a host-aware reading-list MCP server.

Run it (needs the `demo` extra: `uv sync --extra demo`):

    uv run fastmcp run examples/reading_list.py

The tools work identically on every host, but `get_started` tailors its setup
instructions — and `share_link` its deep link — to whichever client is connected,
via `host_from_context`. No `if claude / elif chatgpt` anywhere.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from fastmcp import Context, FastMCP

from mcp_multihost import host_from_context

mcp = FastMCP("Reading List")


@dataclass
class Book:
    title: str
    author: str
    read: bool = False


@dataclass
class Shelf:
    books: list[Book] = field(default_factory=list)


_SHELF = Shelf()  # in-memory; a real server would persist per-user


@mcp.tool
def add_book(title: str, author: str) -> str:
    """Add a book to the reading list."""
    _SHELF.books.append(Book(title=title, author=author))
    return f"Added '{title}' by {author}. The list has {len(_SHELF.books)} book(s)."


@mcp.tool
def list_books() -> str:
    """Show the reading list."""
    if not _SHELF.books:
        return "The reading list is empty. Add a book with add_book."
    lines = [
        f"{'[x]' if b.read else '[ ]'} {b.title} — {b.author}" for b in _SHELF.books
    ]
    return "\n".join(lines)


@mcp.tool
def mark_read(title: str) -> str:
    """Mark a book as read."""
    for book in _SHELF.books:
        if book.title.lower() == title.lower():
            book.read = True
            return f"Marked '{book.title}' as read."
    return f"No book titled '{title}' on the list."


@mcp.tool
def get_started(ctx: Context) -> str:
    """Host-aware setup guide for connecting this server."""
    host = host_from_context(ctx)
    steps = host.connector_setup(
        server_url="https://reading-list.example.com/mcp",
        server_name="Reading List",
    )
    rendered = "\n\n".join(f"### {s.title}\n{s.body_md}" for s in steps)
    return f"You're connected via {host.display_name}. To set this up elsewhere:\n\n{rendered}"


@mcp.tool
def share_link(ctx: Context) -> str:
    """A deep link that opens this host with a prompt to try the reading list."""
    host = host_from_context(ctx)
    link = host.prompt_link("Show me my reading list using the Reading List connector.")
    if link is None:
        return f"{host.display_name} has no prompt deep links — share the MCP URL instead."
    return f"Share this to open {host.display_name} with the prompt prefilled: {link}"
