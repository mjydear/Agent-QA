"""Create a new regression test draft without overwriting user files."""

import hashlib
import re
from pathlib import Path

from .models import FailureReport, RegressionDraft
from .security import validate_repository_path

_MODULE_PATTERN = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def _draft_content(test_name: str, failure: FailureReport) -> str:
    evidence = (failure.evidence or "\n".join(failure.messages) or "No structured evidence").replace('"""', "'''")
    evidence = evidence[:1_500]
    return (
        '"""Regression test draft generated from Agent QA failure evidence.\n\n'
        f"{evidence}\n\n"
        'Replace the placeholder assertion with the smallest reproducible behavior.\n'
        '"""\n\n'
        f"def test_regression_{test_name}():\n"
        '    """TODO: encode the failing behavior as a concrete assertion."""\n'
        "    assert True\n"
    )


def create_regression_test(
    path: str,
    failure: FailureReport,
    test_module: str,
    allowed_root: Path,
) -> RegressionDraft:
    repository = validate_repository_path(path, allowed_root)
    if not _MODULE_PATTERN.fullmatch(test_module):
        raise ValueError("test_module must be a valid Python identifier")
    test_directories = [candidate for candidate in (repository / "tests", repository / "test") if candidate.is_dir()]
    if not test_directories:
        raise ValueError("repository has no existing test directory")
    target = test_directories[0] / f"test_{test_module}.py"
    content = _draft_content(test_module, failure)
    try:
        with target.open("x", encoding="utf-8", newline="\n") as handle:
            handle.write(content)
    except FileExistsError as exc:
        raise ValueError("regression test file already exists") from exc
    digest = hashlib.sha256(content.encode("utf-8")).hexdigest()
    return RegressionDraft(path=str(target), content_hash=digest, content=content)
