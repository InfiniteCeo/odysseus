"""Unit tests for src/settings_scrub.py — secret-key detection and settings scrubbing."""

from src.settings_scrub import is_secret_key, scrub_settings


# ---------------------------------------------------------------------------
# is_secret_key
# ---------------------------------------------------------------------------

def test_detects_api_key_suffix():
    assert is_secret_key("openai_api_key") is True


def test_detects_password_suffix():
    assert is_secret_key("smtp_password") is True


def test_detects_token_suffix():
    assert is_secret_key("access_token") is True


def test_detects_secret_suffix():
    assert is_secret_key("client_secret") is True


def test_non_secret_key():
    assert is_secret_key("username") is False
    assert is_secret_key("display_name") is False
    assert is_secret_key("theme") is False


def test_allowlist_overrides():
    assert is_secret_key("google_pse_cx") is False


def test_none_and_empty():
    assert is_secret_key("") is False
    assert is_secret_key(None) is False


def test_case_insensitive():
    assert is_secret_key("OPENAI_API_KEY") is True
    assert is_secret_key("Smtp_Password") is True


# ---------------------------------------------------------------------------
# scrub_settings
# ---------------------------------------------------------------------------

def test_scrub_flat_settings():
    settings = {"openai_api_key": "sk-123", "theme": "dark"}
    result = scrub_settings(settings)
    assert result["openai_api_key"] == ""
    assert result["theme"] == "dark"


def test_scrub_nested_dict():
    settings = {
        "email_account": {
            "smtp_password": "hunter2",
            "smtp_host": "smtp.example.com",
        }
    }
    result = scrub_settings(settings)
    assert result["email_account"]["smtp_password"] == ""
    assert result["email_account"]["smtp_host"] == "smtp.example.com"


def test_scrub_nested_list():
    settings = {
        "accounts": [
            {"imap_password": "pw1", "name": "Work"},
            {"imap_password": "pw2", "name": "Personal"},
        ]
    }
    result = scrub_settings(settings)
    for account in result["accounts"]:
        assert account["imap_password"] == ""
        assert account["name"] in ("Work", "Personal")


def test_scrub_preserves_empty_secret_values():
    settings = {"api_key": "", "name": "test"}
    result = scrub_settings(settings)
    assert result["api_key"] == ""


def test_scrub_non_string_secret_preserved():
    settings = {"api_key": 12345, "name": "test"}
    result = scrub_settings(settings)
    assert result["api_key"] == 12345


def test_scrub_non_dict_input():
    assert scrub_settings(None) == {}
    assert scrub_settings("not a dict") == {}
    assert scrub_settings(42) == {}
