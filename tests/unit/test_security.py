from pathlib import Path

import pytest

from agent_qa_mcp.security import clamp_timeout, truncate_output, validate_repository_path


def test_validate_repository_path_accepts_child_directory(tmp_path: Path):
    child = tmp_path / "project"
    child.mkdir()

    assert validate_repository_path(str(child), tmp_path) == child.resolve()


def test_validate_repository_path_rejects_file_and_outside_path(tmp_path: Path):
    file_path = tmp_path / "file.txt"
    file_path.write_text("data", encoding="utf-8")
    outside = tmp_path.parent

    with pytest.raises(ValueError, match="directory"):
        validate_repository_path(str(file_path), tmp_path)
    with pytest.raises(ValueError, match="outside"):
        validate_repository_path(str(outside), tmp_path)


def test_clamp_timeout_uses_default_and_bounds():
    assert clamp_timeout(None) == 120
    assert clamp_timeout(0) == 1
    assert clamp_timeout(999) == 300


def test_clamp_timeout_rejects_bool_and_text():
    with pytest.raises(ValueError, match="integer"):
        clamp_timeout(True)
    with pytest.raises(ValueError, match="integer"):
        clamp_timeout("30")  # type: ignore[arg-type]


def test_truncate_output_preserves_complete_utf8_characters():
    value, truncated = truncate_output("你好 world", 5)

    assert truncated is True
    assert value.startswith("你")
    assert "output truncated" in value


def test_truncate_output_keeps_short_text():
    assert truncate_output("ok", 10) == ("ok", False)
