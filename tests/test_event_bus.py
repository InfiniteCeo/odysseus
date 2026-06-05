"""Unit tests for src/event_bus.py — lightweight event bus."""

from unittest.mock import MagicMock, patch
import json
import os

from src.event_bus import (
    set_task_scheduler,
    get_task_scheduler,
    _resolve_event_owner,
)


# ---------------------------------------------------------------------------
# set / get task scheduler
# ---------------------------------------------------------------------------

def test_set_and_get_scheduler():
    mock_scheduler = MagicMock()
    set_task_scheduler(mock_scheduler)
    assert get_task_scheduler() is mock_scheduler
    set_task_scheduler(None)


def test_get_scheduler_default_is_none():
    set_task_scheduler(None)
    assert get_task_scheduler() is None


# ---------------------------------------------------------------------------
# _resolve_event_owner
# ---------------------------------------------------------------------------

def test_resolve_owner_returns_provided_owner():
    assert _resolve_event_owner("alice") == "alice"


def test_resolve_owner_strips_whitespace():
    assert _resolve_event_owner("  bob  ") == "bob"


def test_resolve_owner_empty_string_looks_up_admin(tmp_path):
    auth_file = tmp_path / "auth.json"
    auth_file.write_text(json.dumps({
        "users": {
            "admin_user": {"is_admin": True},
            "regular_user": {"is_admin": False},
        }
    }))
    with patch("src.event_bus.os.path.join", return_value=str(auth_file)):
        with patch("src.event_bus.DATA_DIR", str(tmp_path), create=True):
            result = _resolve_event_owner("")
            assert result == "admin_user"


def test_resolve_owner_none_looks_up_admin(tmp_path):
    auth_file = tmp_path / "auth.json"
    auth_file.write_text(json.dumps({
        "users": {
            "admin_user": {"is_admin": True},
        }
    }))
    with patch("src.event_bus.os.path.join", return_value=str(auth_file)):
        with patch("src.event_bus.DATA_DIR", str(tmp_path), create=True):
            result = _resolve_event_owner(None)
            assert result == "admin_user"


def test_resolve_owner_fallback_to_first_user(tmp_path):
    auth_file = tmp_path / "auth.json"
    auth_file.write_text(json.dumps({
        "users": {
            "only_user": {"is_admin": False},
        }
    }))
    with patch("src.event_bus.os.path.join", return_value=str(auth_file)):
        with patch("src.event_bus.DATA_DIR", str(tmp_path), create=True):
            result = _resolve_event_owner(None)
            assert result == "only_user"


def test_resolve_owner_file_missing_returns_none():
    with patch("src.event_bus.os.path.join", return_value="/nonexistent/auth.json"):
        result = _resolve_event_owner(None)
        assert result is None
