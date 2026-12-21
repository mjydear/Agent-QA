"""MCP server exposing Agent QA domain operations."""

import argparse
import asyncio
import os
from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP

from .failure_parser import parse_test_failure as parse_failure
from .models import FailureReport, ToolError
from .project_inspector import inspect_project as inspect_project_domain
from .pytest_runner import run_pytest as run_pytest_domain
from .regression_writer import create_regression_test as create_regression_domain


def _error(exc: Exception) -> dict[str, str]:
    if isinstance(exc, FileNotFoundError):
        code = "not_found"
        remediation = "Provide an existing repository path under the allowed root."
    elif isinstance(exc, ValueError):
        code = "invalid_input"
        remediation = "Check the tool arguments and retry."
    else:
        code = "tool_error"
        remediation = "Inspect the error message and retry with a valid project."
    return ToolError(code, str(exc), remediation).to_dict()


def build_server(allowed_root: Path) -> FastMCP:
    server = FastMCP(
        "agent-qa-mcp",
        instructions="Run bounded pytest checks and prepare regression test evidence for coding agents.",
    )

    @server.tool(name="inspect_project", description="Inspect a Python repository for pytest support.")
    def inspect_project(path: str) -> dict[str, Any]:
        try:
            return inspect_project_domain(path, allowed_root).to_dict()
        except Exception as exc:
            return _error(exc)

    @server.tool(name="run_tests", description="Run a bounded pytest command in a validated repository.")
    def run_tests(path: str, selector: str | None = None, timeout_seconds: int | None = None) -> dict[str, Any]:
        try:
            return run_pytest_domain(path, selector, timeout_seconds, allowed_root).to_dict()
        except Exception as exc:
            return _error(exc)

    @server.tool(name="parse_test_failure", description="Extract structured evidence from pytest output.")
    def parse_test_failure(output: str) -> dict[str, Any]:
        try:
            return parse_failure(output).to_dict()
        except Exception as exc:
            return _error(exc)

    @server.tool(name="create_regression_test", description="Create a new regression test draft without overwriting files.")
    def create_regression_test(path: str, failure_context: dict[str, Any], test_module: str) -> dict[str, Any]:
        try:
            failure = FailureReport(
                failed_tests=list(failure_context.get("failed_tests", [])),
                exception_types=list(failure_context.get("exception_types", [])),
                locations=list(failure_context.get("locations", [])),
                messages=list(failure_context.get("messages", [])),
                evidence=str(failure_context.get("evidence", "")),
                unparsed=str(failure_context.get("unparsed", "")),
            )
            return create_regression_domain(path, failure, test_module, allowed_root).to_dict()
        except Exception as exc:
            return _error(exc)

    return server


def main() -> None:
    parser = argparse.ArgumentParser(description="Start the Agent QA MCP server over stdio.")
    parser.add_argument("--allowed-root", default=os.getcwd(), help="Root directory that tool paths must stay under")
    args = parser.parse_args()
    build_server(Path(args.allowed_root)).run(transport="stdio")


if __name__ == "__main__":
    main()
