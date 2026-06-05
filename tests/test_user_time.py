"""Unit tests for src/user_time.py — per-request timezone helpers."""

from datetime import datetime, timedelta, timezone

from src.user_time import (
    clear_user_time_context,
    current_datetime_prompt,
    format_utc_offset,
    get_user_tz_name,
    get_user_tz_offset,
    now_user_local,
    set_user_tz_name,
    set_user_tz_offset,
    timezone_label,
)


def setup_function():
    clear_user_time_context()


def teardown_function():
    clear_user_time_context()


# ---------------------------------------------------------------------------
# set / get user timezone offset
# ---------------------------------------------------------------------------

def test_set_and_get_offset():
    set_user_tz_offset(330)
    assert get_user_tz_offset() == 330


def test_set_offset_none_clears():
    set_user_tz_offset(60)
    set_user_tz_offset(None)
    assert get_user_tz_offset() is None


def test_set_offset_empty_string_clears():
    set_user_tz_offset(60)
    set_user_tz_offset("")
    assert get_user_tz_offset() is None


def test_set_offset_invalid_string_ignored():
    set_user_tz_offset("not_a_number")
    assert get_user_tz_offset() is None


def test_set_offset_out_of_range_ignored():
    set_user_tz_offset(9999)
    assert get_user_tz_offset() is None


def test_set_offset_boundary_values():
    set_user_tz_offset(-14 * 60)
    assert get_user_tz_offset() == -840
    clear_user_time_context()
    set_user_tz_offset(14 * 60)
    assert get_user_tz_offset() == 840


# ---------------------------------------------------------------------------
# set / get user timezone name
# ---------------------------------------------------------------------------

def test_set_and_get_tz_name():
    set_user_tz_name("America/New_York")
    assert get_user_tz_name() == "America/New_York"


def test_set_tz_name_none_clears():
    set_user_tz_name("US/Pacific")
    set_user_tz_name(None)
    assert get_user_tz_name() is None


def test_set_tz_name_empty_clears():
    set_user_tz_name("US/Pacific")
    set_user_tz_name("")
    assert get_user_tz_name() is None


def test_set_tz_name_sanitizes_special_chars():
    set_user_tz_name("America/New_York<script>")
    name = get_user_tz_name()
    assert "<script>" not in name


def test_set_tz_name_takes_first_token():
    set_user_tz_name("America/Chicago extra stuff")
    assert get_user_tz_name() == "America/Chicago"


# ---------------------------------------------------------------------------
# format_utc_offset
# ---------------------------------------------------------------------------

def test_format_positive_offset():
    assert format_utc_offset(330) == "+05:30"


def test_format_negative_offset():
    assert format_utc_offset(-300) == "-05:00"


def test_format_zero_offset():
    assert format_utc_offset(0) == "+00:00"


def test_format_none_offset():
    assert format_utc_offset(None) == "+00:00"


# ---------------------------------------------------------------------------
# now_user_local
# ---------------------------------------------------------------------------

def test_now_user_local_with_offset():
    set_user_tz_offset(60)
    utc_time = datetime(2024, 6, 15, 12, 0, 0, tzinfo=timezone.utc)
    local = now_user_local(utc_time)
    assert local.hour == 13


def test_now_user_local_naive_utc_input():
    set_user_tz_offset(0)
    naive = datetime(2024, 6, 15, 12, 0, 0)
    local = now_user_local(naive)
    assert local.hour == 12


def test_now_user_local_no_context():
    clear_user_time_context()
    result = now_user_local()
    assert result is not None


# ---------------------------------------------------------------------------
# timezone_label
# ---------------------------------------------------------------------------

def test_timezone_label_with_name_and_offset():
    set_user_tz_name("Australia/Brisbane")
    set_user_tz_offset(600)
    label = timezone_label()
    assert "Australia/Brisbane" in label
    assert "UTC+10:00" in label


def test_timezone_label_offset_only():
    set_user_tz_offset(-300)
    label = timezone_label()
    assert "UTC-05:00" in label


# ---------------------------------------------------------------------------
# current_datetime_prompt
# ---------------------------------------------------------------------------

def test_current_datetime_prompt_contains_sections():
    set_user_tz_offset(0)
    utc_now = datetime(2024, 6, 15, 12, 0, 0, tzinfo=timezone.utc)
    prompt = current_datetime_prompt(utc_now)
    assert "Current date and time" in prompt
    assert "Saturday" in prompt
    assert "June" in prompt
    assert "2024-06-15" in prompt
    assert "Tomorrow" in prompt


def test_current_datetime_prompt_naive_input():
    set_user_tz_offset(0)
    prompt = current_datetime_prompt(datetime(2024, 1, 1, 0, 0, 0))
    assert "January" in prompt
