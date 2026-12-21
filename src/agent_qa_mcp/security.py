"""Workspace and process safety helpers."""

from pathlib import Path

_MIN_TIMEOUT = 1
_MAX_TIMEOUT = 300
_DEFAULT_TIMEOUT = 120


def validate_repository_path(path: str, allowed_root: Path) -> Path:
    """Return a canonical existing directory below the allowed root."""
    root = allowed_root.expanduser().resolve(strict=True)
    candidate = Path(path).expanduser().resolve(strict=True)
    if not candidate.is_dir():
        raise ValueError("repository path must be a directory")
    try:
        candidate.relative_to(root)
    except ValueError as exc:
        raise ValueError("repository path is outside the allowed root") from exc
    return candidate


def clamp_timeout(timeout_seconds: int | None) -> int:
    """Clamp a requested timeout to the supported execution range."""
    if timeout_seconds is None:
        return _DEFAULT_TIMEOUT
    if isinstance(timeout_seconds, bool):
        raise ValueError("timeout_seconds must be an integer")
    if not isinstance(timeout_seconds, int):
        raise ValueError("timeout_seconds must be an integer")
    return max(_MIN_TIMEOUT, min(_MAX_TIMEOUT, timeout_seconds))


def truncate_output(text: str, max_bytes: int) -> tuple[str, bool]:
    """Limit UTF-8 output without returning a partial code point."""
    if max_bytes < 1:
        raise ValueError("max_bytes must be positive")
    encoded = text.encode("utf-8")
    if len(encoded) <= max_bytes:
        return text, False
    truncated = encoded[:max_bytes].decode("utf-8", errors="ignore")
    return f"{truncated}\n...[output truncated]", True
