"""
Unit tests for `read_secure_file` / `secure_read_text`.

Includes a path-traversal regression test: attempts to escape `safe_data/` via
``..`` segments must fail closed.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from src.server import secure_read_text


def test_secure_read_success(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("ALLOWED_DATA_DIR", raising=False)
    safe = tmp_path / "safe_data"
    safe.mkdir()
    target = safe / "hello.txt"
    target.write_text("workshop", encoding="utf-8")

    out = secure_read_text("hello.txt", allowed_root=safe)
    assert out == "workshop"


def test_secure_read_nested_file(tmp_path: Path) -> None:
    safe = tmp_path / "safe_data"
    nested = safe / "nested"
    nested.mkdir(parents=True)
    (nested / "doc.txt").write_text("inside", encoding="utf-8")

    assert secure_read_text("nested/doc.txt", allowed_root=safe) == "inside"


def test_path_traversal_rejected(tmp_path: Path) -> None:
    """
    Ensure ``..`` cannot escape the allowed root (classic traversal attempt).

    This is the critical security test for the file-reading tool.
    """
    safe = tmp_path / "safe_data"
    safe.mkdir()
    (safe / "secret.txt").write_text("allowed", encoding="utf-8")

    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "leak.txt").write_text("forbidden", encoding="utf-8")

    # From `safe`, walk up and into ../outside/leak.txt
    rel = Path("..") / "outside" / "leak.txt"
    with pytest.raises(ValueError, match="escapes"):
        secure_read_text(str(rel), allowed_root=safe)


def test_absolute_path_rejected(tmp_path: Path) -> None:
    safe = tmp_path / "safe_data"
    safe.mkdir()
    with pytest.raises(ValueError, match="Absolute paths"):
        secure_read_text(str(safe / "x.txt"), allowed_root=safe)


def test_nonexistent_file(tmp_path: Path) -> None:
    safe = tmp_path / "safe_data"
    safe.mkdir()
    with pytest.raises(FileNotFoundError):
        secure_read_text("missing.txt", allowed_root=safe)


def test_empty_path_rejected(tmp_path: Path) -> None:
    safe = tmp_path / "safe_data"
    safe.mkdir()
    with pytest.raises(ValueError, match="non-empty"):
        secure_read_text("  ", allowed_root=safe)


def test_allowed_data_dir_env_used_when_no_override(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    safe = tmp_path / "via_env"
    safe.mkdir()
    (safe / "env.txt").write_text("ok", encoding="utf-8")
    monkeypatch.setenv("ALLOWED_DATA_DIR", str(safe))
    monkeypatch.chdir(tmp_path)

    assert secure_read_text("env.txt") == "ok"
