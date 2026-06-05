"""Unit tests for webhook validation helpers in src/webhook_manager.py."""

import ipaddress
import sys
import types
import pytest
from unittest.mock import MagicMock, patch

# Ensure src.database stub has the Webhook model before importing the module.
if "src.database" in sys.modules:
    _db = sys.modules["src.database"]
    if not hasattr(_db, "Webhook"):
        _db.Webhook = MagicMock()
else:
    _db = types.ModuleType("src.database")
    _db.SessionLocal = MagicMock()
    _db.Webhook = MagicMock()
    sys.modules["src.database"] = _db

from src.webhook_manager import (
    ALLOWED_EVENTS,
    _ip_is_private,
    _is_private_url,
    validate_webhook_url,
    validate_events,
    sanitize_error,
)


# ---------------------------------------------------------------------------
# _ip_is_private
# ---------------------------------------------------------------------------

def test_loopback_is_private():
    assert _ip_is_private(ipaddress.ip_address("127.0.0.1")) is True


def test_private_10_is_private():
    assert _ip_is_private(ipaddress.ip_address("10.0.0.1")) is True


def test_private_172_is_private():
    assert _ip_is_private(ipaddress.ip_address("172.16.5.1")) is True


def test_private_192_is_private():
    assert _ip_is_private(ipaddress.ip_address("192.168.1.1")) is True


def test_link_local_is_private():
    assert _ip_is_private(ipaddress.ip_address("169.254.1.1")) is True


def test_ipv6_loopback_is_private():
    assert _ip_is_private(ipaddress.ip_address("::1")) is True


def test_public_ip_is_not_private():
    assert _ip_is_private(ipaddress.ip_address("8.8.8.8")) is False


def test_ipv4_mapped_ipv6_private():
    # ::ffff:127.0.0.1 is IPv4-mapped IPv6 for loopback
    addr = ipaddress.ip_address("::ffff:127.0.0.1")
    assert _ip_is_private(addr) is True


# ---------------------------------------------------------------------------
# _is_private_url
# ---------------------------------------------------------------------------

def test_localhost_is_private():
    assert _is_private_url("http://localhost/webhook") is True


def test_metadata_is_private():
    assert _is_private_url("http://metadata.google.internal/latest") is True


def test_local_suffix_is_private():
    assert _is_private_url("http://server.local/api") is True


def test_ip_literal_private():
    assert _is_private_url("http://192.168.1.1:8080/hook") is True


def test_public_url_not_private():
    with patch("src.webhook_manager._resolve_hostname_ips") as mock_resolve:
        mock_resolve.return_value = [ipaddress.ip_address("93.184.216.34")]
        assert _is_private_url("https://example.com/webhook") is False


def test_empty_hostname_is_private():
    assert _is_private_url("http:///path") is True


# ---------------------------------------------------------------------------
# validate_webhook_url
# ---------------------------------------------------------------------------

def test_validate_good_url():
    with patch("src.webhook_manager._resolve_hostname_ips") as mock_resolve:
        mock_resolve.return_value = [ipaddress.ip_address("93.184.216.34")]
        result = validate_webhook_url("  https://hooks.example.com/hook  ")
        assert result == "https://hooks.example.com/hook"


def test_validate_rejects_too_long():
    with pytest.raises(ValueError, match="too long"):
        validate_webhook_url("https://example.com/" + "a" * 2100)


def test_validate_rejects_ftp():
    with pytest.raises(ValueError, match="http"):
        validate_webhook_url("ftp://example.com/hook")


def test_validate_rejects_no_hostname():
    with pytest.raises(ValueError, match="hostname"):
        validate_webhook_url("http:///hook")


def test_validate_rejects_private():
    with pytest.raises(ValueError, match="private"):
        validate_webhook_url("http://192.168.1.1/hook")


# ---------------------------------------------------------------------------
# validate_events
# ---------------------------------------------------------------------------

def test_validate_single_event():
    assert validate_events("session.created") == "session.created"


def test_validate_multiple_events():
    result = validate_events("session.created, chat.completed")
    assert "session.created" in result
    assert "chat.completed" in result


def test_validate_events_strips_whitespace():
    result = validate_events("  session.created  ,  chat.completed  ")
    assert result == "session.created,chat.completed"


def test_validate_events_rejects_empty():
    with pytest.raises(ValueError, match="At least one"):
        validate_events("")


def test_validate_events_rejects_invalid():
    with pytest.raises(ValueError, match="Invalid"):
        validate_events("not.a.valid.event")


# ---------------------------------------------------------------------------
# sanitize_error
# ---------------------------------------------------------------------------

def test_sanitize_strips_ip():
    result = sanitize_error("Connection refused to 192.168.1.100:8080")
    assert "192.168.1.100" not in result
    assert "[redacted]" in result


def test_sanitize_strips_url():
    result = sanitize_error("Failed to connect to https://secret-server.corp.net/api")
    assert "secret-server" not in result
    assert "[redacted-url]" in result


def test_sanitize_truncates():
    long_msg = "x" * 500
    result = sanitize_error(long_msg, max_len=200)
    assert len(result) <= 200
