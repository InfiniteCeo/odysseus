# core/shared_utils.py
"""Shared utility functions extracted from duplicated patterns across the codebase.

Provides:
  - sanitize_filename: safe filesystem names from user input
  - isoformat_or_none / isoformat_z: consistent datetime serialization
  - safe_json_parse: tolerant JSON parsing with fallback
  - load_json_file / save_json_file: file-backed JSON with error handling
  - db_session: context manager for SessionLocal lifecycle
"""

from __future__ import annotations

import json
import re
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Any, Optional, TypeVar, Union

T = TypeVar("T")


# ---------------------------------------------------------------------------
# Filename sanitization
# ---------------------------------------------------------------------------

_SAFE_FILENAME_RE = re.compile(r"[^A-Za-z0-9._-]")


def sanitize_filename(name: str, *, max_length: int = 128, fallback: str = "file") -> str:
    """Return a conservative filename safe for Content-Disposition and local FS.

    Replaces any character outside [A-Za-z0-9._-] with underscore, truncates
    to *max_length*, and falls back to *fallback* if the result is empty or
    a directory traversal alias.
    """
    safe = _SAFE_FILENAME_RE.sub("_", str(name or ""))[:max_length]
    if not safe or safe in {".", ".."}:
        safe = fallback
    return safe


# ---------------------------------------------------------------------------
# Datetime serialization
# ---------------------------------------------------------------------------

def isoformat_or_none(dt: Optional[datetime]) -> Optional[str]:
    """Return ``dt.isoformat()`` or ``None`` if *dt* is falsy."""
    return dt.isoformat() if dt else None


def isoformat_z(dt: Optional[datetime]) -> Optional[str]:
    """Return ``dt.isoformat() + 'Z'`` or ``None`` if *dt* is falsy.

    Use for timestamps stored as naive UTC (SQLite convention in this codebase).
    """
    return (dt.isoformat() + "Z") if dt else None


# ---------------------------------------------------------------------------
# JSON helpers
# ---------------------------------------------------------------------------

def safe_json_parse(raw: Optional[str], *, default: Any = None) -> Any:
    """Parse *raw* as JSON, returning *default* on failure or if *raw* is falsy.

    Catches JSONDecodeError and TypeError so callers don't need boilerplate
    try/except around potentially-None or corrupt stored JSON.
    """
    if not raw:
        return default
    try:
        return json.loads(raw)
    except (json.JSONDecodeError, TypeError):
        return default


def load_json_file(path: Union[str, Path], *, default: Any = None) -> Any:
    """Read and parse a JSON file, returning *default* on any failure.

    Handles FileNotFoundError, PermissionError, JSONDecodeError gracefully.
    """
    try:
        text = Path(path).read_text(encoding="utf-8")
        return json.loads(text)
    except (FileNotFoundError, PermissionError, json.JSONDecodeError, OSError):
        return default


def save_json_file(path: Union[str, Path], data: Any, *, indent: Optional[int] = 2) -> None:
    """Atomically persist *data* as JSON via core.atomic_io."""
    from core.atomic_io import atomic_write_json
    atomic_write_json(str(path), data, indent=indent)


# ---------------------------------------------------------------------------
# Database session context manager
# ---------------------------------------------------------------------------

@contextmanager
def db_session():
    """Yield a SQLAlchemy session that is guaranteed to close on exit.

    Usage::

        with db_session() as db:
            rows = db.query(Model).all()

    Replaces the pervasive ``db = SessionLocal(); try: ... finally: db.close()``
    pattern (190+ occurrences in routes/).
    """
    from core.database import SessionLocal
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
