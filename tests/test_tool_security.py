"""Unit tests for src/tool_security.py — tool access control."""

from src.tool_security import (
    NON_ADMIN_BLOCKED_TOOLS,
    is_public_blocked_tool,
    blocked_tools_for_owner,
)


# ---------------------------------------------------------------------------
# is_public_blocked_tool
# ---------------------------------------------------------------------------

def test_blocks_bash():
    assert is_public_blocked_tool("bash") is True


def test_blocks_python():
    assert is_public_blocked_tool("python") is True


def test_blocks_read_file():
    assert is_public_blocked_tool("read_file") is True


def test_blocks_manage_memory():
    assert is_public_blocked_tool("manage_memory") is True


def test_blocks_send_email():
    assert is_public_blocked_tool("send_email") is True


def test_blocks_mcp_prefixed_tools():
    assert is_public_blocked_tool("mcp__github__list_repos") is True
    assert is_public_blocked_tool("mcp__custom_tool") is True


def test_allows_safe_tools():
    assert is_public_blocked_tool("web_search") is False
    assert is_public_blocked_tool("web_fetch") is False


def test_none_and_empty_not_blocked():
    assert is_public_blocked_tool(None) is False
    assert is_public_blocked_tool("") is False


def test_non_string_fails_closed():
    assert is_public_blocked_tool(123) is True
    assert is_public_blocked_tool(["bash"]) is True


# ---------------------------------------------------------------------------
# blocked_tools_for_owner — with mocked auth
# ---------------------------------------------------------------------------

def test_blocked_tools_for_admin_returns_empty(monkeypatch):
    """Admin users should get no blocked tools."""
    import src.tool_security as ts
    monkeypatch.setattr(ts, "owner_is_admin_or_single_user", lambda owner: True)
    assert blocked_tools_for_owner("admin") == set()


def test_blocked_tools_for_public_user(monkeypatch):
    """Non-admin users should get the full blocklist."""
    import src.tool_security as ts
    monkeypatch.setattr(ts, "owner_is_admin_or_single_user", lambda owner: False)
    result = blocked_tools_for_owner("public_user")
    assert result == set(NON_ADMIN_BLOCKED_TOOLS)
    assert "bash" in result
