from mcp_multihost import HostAdapter, all_hosts, detect, get, register


def test_detect_claude_variants():
    for name in ("Claude", "claude-ai", "Anthropic Claude for Desktop"):
        assert detect(name).key == "claude"


def test_detect_chatgpt_variants():
    for name in ("ChatGPT", "openai-mcp", "chatgpt web"):
        assert detect(name).key == "chatgpt"


def test_detect_unknown_falls_back_to_generic():
    for name in ("mcp-inspector", "cursor", None, ""):
        assert detect(name).key == "generic"


def test_get_unknown_key_returns_generic():
    assert get("nope").key == "generic"


def test_all_hosts_excludes_generic():
    keys = [a.key for a in all_hosts()]
    assert "generic" not in keys
    assert keys[0] == "claude"


def test_register_custom_adapter_wins_detection():
    class GeminiAdapter(HostAdapter):
        key = "gemini"
        display_name = "Gemini"
        aliases = ("gemini", "google")

    register(GeminiAdapter())
    try:
        assert detect("Google Gemini CLI").key == "gemini"
        assert get("gemini").display_name == "Gemini"
        assert "gemini" in [a.key for a in all_hosts()]
    finally:
        # restore built-in ordering for other tests
        from mcp_multihost import registry

        registry._ORDERED[:] = [a for a in registry._ORDERED if a.key != "gemini"]
        registry._BY_KEY.pop("gemini", None)


def test_register_replaces_same_key():
    class CustomClaude(HostAdapter):
        key = "claude"
        display_name = "Claude (custom)"
        aliases = ("claude",)

    original = get("claude")
    register(CustomClaude())
    try:
        assert get("claude").display_name == "Claude (custom)"
        assert sum(1 for a in all_hosts() if a.key == "claude") == 1
    finally:
        register(original)
