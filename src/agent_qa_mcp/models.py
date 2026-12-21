"""Typed results returned by Agent QA tools."""

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(frozen=True)
class ProjectInspection:
    path: str
    is_python_project: bool
    has_pytest_config: bool
    test_directories: list[str] = field(default_factory=list)
    recommended_command: list[str] = field(default_factory=lambda: ["python", "-m", "pytest"])
    warnings: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class TestRunResult:
    path: str
    command: list[str]
    status: str
    exit_code: int | None
    duration_seconds: float
    stdout: str
    stderr: str
    output_truncated: bool = False
    error_code: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class FailureReport:
    failed_tests: list[str] = field(default_factory=list)
    exception_types: list[str] = field(default_factory=list)
    locations: list[str] = field(default_factory=list)
    messages: list[str] = field(default_factory=list)
    evidence: str = ""
    unparsed: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class RegressionDraft:
    path: str
    content_hash: str
    content: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ToolError:
    error_code: str
    message: str
    remediation: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
