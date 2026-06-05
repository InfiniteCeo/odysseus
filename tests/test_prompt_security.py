"""Unit tests for src/prompt_security.py — prompt-injection hardening."""

from src.prompt_security import (
    UNTRUSTED_CONTEXT_HEADER,
    UNTRUSTED_CONTEXT_POLICY,
    untrusted_context_message,
)


def test_untrusted_context_message_structure():
    msg = untrusted_context_message("web_search", "some content")
    assert msg["role"] == "user"
    assert msg["metadata"]["trusted"] is False
    assert msg["metadata"]["source"] == "web_search"


def test_untrusted_context_message_wraps_content():
    msg = untrusted_context_message("email", "Hello world")
    assert "<<<UNTRUSTED_SOURCE_DATA>>>" in msg["content"]
    assert "Hello world" in msg["content"]
    assert "<<<END_UNTRUSTED_SOURCE_DATA>>>" in msg["content"]


def test_untrusted_context_message_includes_header():
    msg = untrusted_context_message("docs", "data")
    assert UNTRUSTED_CONTEXT_HEADER in msg["content"]


def test_untrusted_context_message_label_in_content():
    msg = untrusted_context_message("memory_result", "data")
    assert "Source: memory_result" in msg["content"]


def test_untrusted_context_message_none_content():
    msg = untrusted_context_message("test", None)
    assert "<<<UNTRUSTED_SOURCE_DATA>>>" in msg["content"]
    # None becomes empty string
    assert "None" not in msg["content"]


def test_untrusted_context_message_non_string_content():
    msg = untrusted_context_message("test", 12345)
    assert "12345" in msg["content"]


def test_policy_string_non_empty():
    assert len(UNTRUSTED_CONTEXT_POLICY) > 0
    assert "external content" in UNTRUSTED_CONTEXT_POLICY
