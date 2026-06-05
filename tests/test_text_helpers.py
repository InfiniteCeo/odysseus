"""Unit tests for src/text_helpers.py — think-tag stripping and reasoning-prose removal."""

from src.text_helpers import strip_think


# ---------------------------------------------------------------------------
# Closed <think> / <thinking> blocks
# ---------------------------------------------------------------------------

def test_strip_closed_think_block():
    assert strip_think("<think>internal</think>Hello") == "Hello"


def test_strip_closed_thinking_block():
    assert strip_think("<thinking>internal</thinking>Hello") == "Hello"


def test_strip_nested_think_blocks():
    text = "<think><think>deep</think></think>Answer"
    assert strip_think(text) == "Answer"


def test_strip_multiple_closed_think_blocks():
    text = "<think>a</think> middle <think>b</think> end"
    result = strip_think(text)
    assert "<think>" not in result
    assert "middle" in result
    assert "end" in result


# ---------------------------------------------------------------------------
# Dangling / orphan tags
# ---------------------------------------------------------------------------

def test_strip_unclosed_think_tag():
    assert strip_think("<think>leaked reasoning never closed").strip() == ""


def test_strip_orphan_close_tag():
    result = strip_think("</think>Hello")
    assert "Hello" in result
    assert "</think>" not in result


# ---------------------------------------------------------------------------
# Attributes on think tags
# ---------------------------------------------------------------------------

def test_strip_think_with_attributes():
    text = '<think time="0.42">reasoning</think>Answer'
    assert strip_think(text) == "Answer"


def test_strip_thinking_with_attributes():
    text = '<thinking time="1.2">blah</thinking>Answer'
    assert strip_think(text) == "Answer"


# ---------------------------------------------------------------------------
# Edge cases
# ---------------------------------------------------------------------------

def test_strip_think_empty_input():
    assert strip_think("") == ""
    assert strip_think(None) == ""


def test_strip_think_no_tags():
    assert strip_think("Just a normal response") == "Just a normal response"


def test_strip_think_case_insensitive():
    assert strip_think("<THINK>reason</THINK>Answer") == "Answer"
    assert strip_think("<Think>reason</Think>Answer") == "Answer"


# ---------------------------------------------------------------------------
# Qwen / prompt-echo stripping
# ---------------------------------------------------------------------------

def test_strip_qwen_thinking_process():
    text = "Thinking Process: Let me analyze this.\n\n**The answer is 42.**"
    result = strip_think(text, prompt_echo=True)
    assert "Thinking Process" not in result
    assert "42" in result


def test_strip_prompt_echo_the_user_asks():
    text = "The user asks: what is 2+2?\n\n**Answer: 4.**"
    result = strip_think(text, prompt_echo=True)
    assert "The user asks" not in result
    assert "4" in result


# ---------------------------------------------------------------------------
# Reasoning prose (opt-in)
# ---------------------------------------------------------------------------

def test_prose_strips_leading_reasoning():
    text = "I need to think about this carefully.\n\nThe answer is 42."
    result = strip_think(text, prose=True)
    assert "I need to think" not in result
    assert "42" in result


def test_prose_preserves_single_paragraph():
    text = "I need to think about this."
    result = strip_think(text, prose=True)
    assert result == text


def test_prose_disabled_by_default():
    text = "I need to think about this carefully.\n\nThe answer is 42."
    result = strip_think(text, prose=False)
    assert "I need to think" in result
