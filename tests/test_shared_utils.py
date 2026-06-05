"""Tests for core.shared_utils — shared utility functions."""

import json
import os
import tempfile
from datetime import datetime
from pathlib import Path

import pytest

from core.shared_utils import (
    sanitize_filename,
    isoformat_or_none,
    isoformat_z,
    safe_json_parse,
    load_json_file,
    save_json_file,
    db_session,
)


# ---------------------------------------------------------------------------
# sanitize_filename
# ---------------------------------------------------------------------------

class TestSanitizeFilename:
    def test_basic(self):
        assert sanitize_filename("hello.txt") == "hello.txt"

    def test_special_chars_replaced(self):
        assert sanitize_filename("my file (1).txt") == "my_file__1_.txt"

    def test_truncation(self):
        long_name = "a" * 200
        result = sanitize_filename(long_name)
        assert len(result) == 128

    def test_empty_uses_fallback(self):
        assert sanitize_filename("") == "file"
        assert sanitize_filename("", fallback="untitled") == "untitled"

    def test_dots_use_fallback(self):
        assert sanitize_filename("..") == "file"
        assert sanitize_filename(".") == "file"

    def test_none_input(self):
        assert sanitize_filename(None) == "file"

    def test_custom_max_length(self):
        result = sanitize_filename("a" * 50, max_length=10)
        assert len(result) == 10


# ---------------------------------------------------------------------------
# isoformat_or_none / isoformat_z
# ---------------------------------------------------------------------------

class TestDatetimeSerialization:
    def test_isoformat_or_none_with_value(self):
        dt = datetime(2024, 1, 15, 10, 30, 0)
        assert isoformat_or_none(dt) == "2024-01-15T10:30:00"

    def test_isoformat_or_none_with_none(self):
        assert isoformat_or_none(None) is None

    def test_isoformat_z_with_value(self):
        dt = datetime(2024, 1, 15, 10, 30, 0)
        assert isoformat_z(dt) == "2024-01-15T10:30:00Z"

    def test_isoformat_z_with_none(self):
        assert isoformat_z(None) is None


# ---------------------------------------------------------------------------
# safe_json_parse
# ---------------------------------------------------------------------------

class TestSafeJsonParse:
    def test_valid_json(self):
        assert safe_json_parse('{"key": "value"}') == {"key": "value"}

    def test_valid_list(self):
        assert safe_json_parse('[1, 2, 3]') == [1, 2, 3]

    def test_none_returns_default(self):
        assert safe_json_parse(None) is None
        assert safe_json_parse(None, default={}) == {}

    def test_empty_string_returns_default(self):
        assert safe_json_parse("") is None
        assert safe_json_parse("", default=[]) == []

    def test_invalid_json_returns_default(self):
        assert safe_json_parse("not json") is None
        assert safe_json_parse("{broken", default={}) == {}

    def test_custom_default(self):
        assert safe_json_parse("invalid", default="fallback") == "fallback"


# ---------------------------------------------------------------------------
# load_json_file / save_json_file
# ---------------------------------------------------------------------------

class TestJsonFileIO:
    def test_load_existing_file(self, tmp_path):
        p = tmp_path / "test.json"
        p.write_text(json.dumps({"hello": "world"}), encoding="utf-8")
        assert load_json_file(p) == {"hello": "world"}

    def test_load_missing_file(self, tmp_path):
        p = tmp_path / "nonexistent.json"
        assert load_json_file(p) is None
        assert load_json_file(p, default={}) == {}

    def test_load_corrupt_file(self, tmp_path):
        p = tmp_path / "bad.json"
        p.write_text("not valid json!", encoding="utf-8")
        assert load_json_file(p, default={}) == {}

    def test_save_and_reload(self, tmp_path):
        p = tmp_path / "out.json"
        save_json_file(p, {"count": 42})
        assert load_json_file(p) == {"count": 42}

    def test_save_creates_parent_dirs(self, tmp_path):
        p = tmp_path / "a" / "b" / "c.json"
        save_json_file(p, [1, 2, 3])
        assert load_json_file(p) == [1, 2, 3]


# ---------------------------------------------------------------------------
# db_session
# ---------------------------------------------------------------------------

class TestDbSession:
    def test_context_manager_closes(self, monkeypatch):
        """db_session() yields a session and closes it on exit."""
        closed = []

        class FakeSession:
            def close(self):
                closed.append(True)

        monkeypatch.setattr(
            "core.shared_utils.SessionLocal",
            lambda: FakeSession(),
            raising=False,
        )
        # Patch at the import location used by db_session
        import core.shared_utils
        import core.database

        original = getattr(core.database, "SessionLocal", None)
        core.database.SessionLocal = lambda: FakeSession()
        try:
            with db_session() as s:
                assert isinstance(s, FakeSession)
            assert closed == [True]
        finally:
            if original:
                core.database.SessionLocal = original
