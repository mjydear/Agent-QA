"""Inspect Python repositories without executing project code."""

from pathlib import Path

from .models import ProjectInspection
from .security import validate_repository_path

_PROJECT_MARKERS = ("pyproject.toml", "setup.py", "setup.cfg", "requirements.txt")
_PYTEST_CONFIGS = ("pyproject.toml", "pytest.ini", "setup.cfg", "tox.ini")


def inspect_project(path: str, allowed_root: Path) -> ProjectInspection:
    repository = validate_repository_path(path, allowed_root)
    entries = {entry.name for entry in repository.iterdir()}
    is_python_project = any(marker in entries for marker in _PROJECT_MARKERS)
    has_pytest_config = any(marker in entries for marker in _PYTEST_CONFIGS)
    test_directories = sorted(
        str(entry.relative_to(repository)).replace("\\", "/")
        for entry in repository.rglob("*")
        if entry.is_dir() and entry.name in {"tests", "test"}
    )
    warnings: list[str] = []
    if not is_python_project:
        warnings.append("No Python project marker was found")
    if not has_pytest_config:
        warnings.append("No pytest configuration file was found")
    if not test_directories:
        warnings.append("No test directory was found")
    return ProjectInspection(
        path=str(repository),
        is_python_project=is_python_project,
        has_pytest_config=has_pytest_config,
        test_directories=test_directories,
        warnings=warnings,
    )
