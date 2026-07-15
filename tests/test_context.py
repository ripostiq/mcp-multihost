from types import SimpleNamespace

from mcp_multihost import client_name_from_context, host_from_context


def fastmcp_like_ctx(name):
    client_info = SimpleNamespace(name=name)
    params = SimpleNamespace(clientInfo=client_info)
    session = SimpleNamespace(client_params=params)
    return SimpleNamespace(session=session)


def test_extracts_client_name_from_fastmcp_shape():
    assert client_name_from_context(fastmcp_like_ctx("Claude")) == "Claude"


def test_snake_case_client_info_shape():
    params = SimpleNamespace(client_info=SimpleNamespace(name="chatgpt"))
    ctx = SimpleNamespace(session=SimpleNamespace(client_params=params))
    assert client_name_from_context(ctx) == "chatgpt"


def test_missing_client_info_returns_none():
    assert client_name_from_context(SimpleNamespace()) is None
    assert client_name_from_context(fastmcp_like_ctx("")) is None


def test_host_from_context_detects_and_falls_back():
    assert host_from_context(fastmcp_like_ctx("Claude Desktop")).key == "claude"
    assert host_from_context(fastmcp_like_ctx("mcp-inspector")).key == "generic"
    assert host_from_context(SimpleNamespace()).key == "generic"
