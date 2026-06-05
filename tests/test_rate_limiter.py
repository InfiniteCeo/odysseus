"""Unit tests for src/rate_limiter.py — sliding-window rate limiter."""

import time
from unittest.mock import patch

from src.rate_limiter import RateLimiter


def test_allows_up_to_max_requests():
    limiter = RateLimiter(max_requests=3, window_seconds=60)
    assert limiter.check("ip1") is True
    assert limiter.check("ip1") is True
    assert limiter.check("ip1") is True
    assert limiter.check("ip1") is False


def test_different_keys_are_independent():
    limiter = RateLimiter(max_requests=1, window_seconds=60)
    assert limiter.check("ip1") is True
    assert limiter.check("ip2") is True
    assert limiter.check("ip1") is False
    assert limiter.check("ip2") is False


def test_window_expiry_allows_new_requests():
    limiter = RateLimiter(max_requests=1, window_seconds=1)
    assert limiter.check("ip1") is True
    assert limiter.check("ip1") is False
    time.sleep(1.1)
    assert limiter.check("ip1") is True


def test_cleanup_removes_stale_entries():
    limiter = RateLimiter(max_requests=5, window_seconds=1)
    limiter._cleanup_interval = 0  # force cleanup every call
    limiter.check("stale_ip")
    time.sleep(1.1)
    # Next check triggers cleanup
    limiter.check("other_ip")
    assert "stale_ip" not in limiter._log


def test_single_request_allowed():
    limiter = RateLimiter(max_requests=1, window_seconds=60)
    assert limiter.check("x") is True
    assert limiter.check("x") is False
