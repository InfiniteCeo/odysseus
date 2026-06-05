"""Unit tests for src/url_security.py — SSRF protection and URL validation."""

import ipaddress
from unittest.mock import patch

from src.url_security import (
    _blocked_ip,
    is_public_http_url,
    validate_public_http_url,
)


# ---------------------------------------------------------------------------
# _blocked_ip
# ---------------------------------------------------------------------------

def test_blocked_loopback_ipv4():
    assert _blocked_ip(ipaddress.ip_address("127.0.0.1")) is True


def test_blocked_loopback_ipv6():
    assert _blocked_ip(ipaddress.ip_address("::1")) is True


def test_blocked_private_10():
    assert _blocked_ip(ipaddress.ip_address("10.0.0.1")) is True


def test_blocked_private_172():
    assert _blocked_ip(ipaddress.ip_address("172.16.0.1")) is True


def test_blocked_private_192():
    assert _blocked_ip(ipaddress.ip_address("192.168.1.1")) is True


def test_blocked_link_local():
    assert _blocked_ip(ipaddress.ip_address("169.254.1.1")) is True


def test_public_ip_not_blocked():
    assert _blocked_ip(ipaddress.ip_address("8.8.8.8")) is False


def test_public_ipv6_not_blocked():
    assert _blocked_ip(ipaddress.ip_address("2001:4860:4860::8888")) is False


# ---------------------------------------------------------------------------
# is_public_http_url
# ---------------------------------------------------------------------------

def test_public_url_accepted():
    with patch("src.url_security._resolve_hostname_ips") as mock_resolve:
        mock_resolve.return_value = [ipaddress.ip_address("93.184.216.34")]
        assert is_public_http_url("https://example.com/path") is True


def test_rejects_non_http_scheme():
    assert is_public_http_url("ftp://example.com") is False
    assert is_public_http_url("file:///etc/passwd") is False


def test_rejects_empty_and_none():
    assert is_public_http_url("") is False
    assert is_public_http_url(None) is False


def test_rejects_localhost():
    assert is_public_http_url("http://localhost/api") is False


def test_rejects_internal_hostnames():
    assert is_public_http_url("http://metadata.google.internal/latest") is False


def test_rejects_internal_suffix():
    assert is_public_http_url("http://server.local/api") is False
    assert is_public_http_url("http://host.internal/api") is False


def test_rejects_private_ip_literal():
    assert is_public_http_url("http://192.168.1.1/admin") is False
    assert is_public_http_url("http://10.0.0.1/api") is False
    assert is_public_http_url("http://127.0.0.1:8080/") is False


# ---------------------------------------------------------------------------
# validate_public_http_url
# ---------------------------------------------------------------------------

def test_validate_returns_cleaned_url():
    with patch("src.url_security._resolve_hostname_ips") as mock_resolve:
        mock_resolve.return_value = [ipaddress.ip_address("93.184.216.34")]
        result = validate_public_http_url("  https://example.com  ")
        assert result == "https://example.com"


def test_validate_rejects_too_long_url():
    import pytest
    with pytest.raises(ValueError, match="too long"):
        validate_public_http_url("https://example.com/" + "a" * 2100)


def test_validate_rejects_private_url():
    import pytest
    with pytest.raises(ValueError, match="public"):
        validate_public_http_url("http://192.168.1.1/api")
