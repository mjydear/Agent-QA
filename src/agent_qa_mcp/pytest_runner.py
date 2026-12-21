"""Bounded pytest subprocess execution."""

from pathlib import Path
import subprocess
import sys
import time

from .models import TestRunResult
from .security import clamp_timeout, truncate_output, validate_repository_path

_MAX_OUTPUT_BYTES = 20_000
_MAX_SELECTOR_LENGTH = 500


def run_pytest(
    path: str,
    selector: str | None,
    timeout_seconds: int | None,
    allowed_root: Path,
) -> TestRunResult:
    repository = validate_repository_path(path, allowed_root)
    normalized_selector = (selector or "").strip()
    if len(normalized_selector) > _MAX_SELECTOR_LENGTH:
        raise ValueError("selector is too long")
    command = [sys.executable, "-m", "pytest", "-q"]
    if normalized_selector:
        command.append(normalized_selector)
    timeout = clamp_timeout(timeout_seconds)
    started = time.monotonic()
    try:
        completed = subprocess.run(
            command,
            cwd=repository,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            shell=False,
            timeout=timeout,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        duration = time.monotonic() - started
        stdout = exc.stdout or ""
        stderr = exc.stderr or ""
        bounded_stdout, stdout_truncated = truncate_output(stdout, _MAX_OUTPUT_BYTES)
        bounded_stderr, stderr_truncated = truncate_output(stderr, _MAX_OUTPUT_BYTES)
        return TestRunResult(
            path=str(repository),
            command=command,
            status="timed_out",
            exit_code=None,
            duration_seconds=duration,
            stdout=bounded_stdout,
            stderr=bounded_stderr,
            output_truncated=stdout_truncated or stderr_truncated,
            error_code="test_timeout",
        )
    except OSError as exc:
        duration = time.monotonic() - started
        return TestRunResult(
            path=str(repository),
            command=command,
            status="error",
            exit_code=None,
            duration_seconds=duration,
            stdout="",
            stderr=str(exc),
            error_code="process_error",
        )
    duration = time.monotonic() - started
    stdout, stdout_truncated = truncate_output(completed.stdout, _MAX_OUTPUT_BYTES)
    stderr, stderr_truncated = truncate_output(completed.stderr, _MAX_OUTPUT_BYTES)
    return TestRunResult(
        path=str(repository),
        command=command,
        status="passed" if completed.returncode == 0 else "failed",
        exit_code=completed.returncode,
        duration_seconds=duration,
        stdout=stdout,
        stderr=stderr,
        output_truncated=stdout_truncated or stderr_truncated,
    )
