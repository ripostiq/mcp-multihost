from mcp_multihost import get


def test_claude_prompt_link_is_encoded():
    link = get("claude").prompt_link("hello world & more?")
    assert link.startswith("https://claude.ai/new?q=")
    assert " " not in link and "&" not in link.split("?q=")[1]


def test_claude_desktop_link_rewrites_scheme():
    claude = get("claude")
    web = claude.prompt_link("hi")
    assert claude.desktop_link(web).startswith("claude://claude.ai/new?q=")
    assert claude.desktop_link("https://example.com") is None


def test_chatgpt_prompt_link():
    link = get("chatgpt").prompt_link("recommend a book")
    assert link.startswith("https://chatgpt.com/?q=")


def test_generic_has_no_deep_links():
    generic = get("generic")
    assert generic.prompt_link("hi") is None
    assert generic.desktop_link("https://example.com") is None


def test_every_host_produces_setup_steps():
    for key in ("claude", "chatgpt", "generic"):
        steps = get(key).connector_setup(
            server_url="https://example.com/mcp", server_name="Demo"
        )
        assert steps, key
        assert all(s.title and s.body_md for s in steps)
        assert any("https://example.com/mcp" in s.body_md for s in steps)


def test_widget_capability_flags():
    assert get("chatgpt").supports_widgets is True
    assert get("claude").supports_widgets is False
