# Agent QA MCP Plugin Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a tested local MCP server that lets an Agent inspect a Python project, run pytest safely, parse failures, and draft regression tests, with a daily GitHub Actions quality workflow.

**Architecture:** The MCP transport layer delegates to small domain modules. `security.py` validates paths and limits process execution, `pytest_runner.py` runs pytest, `failure_parser.py` extracts evidence, and `regression_writer.py` writes new test drafts. Unit and fixture-based integration tests validate the domain independently from a host Agent.

**Tech Stack:** Python 3.11+, `pytest`, `pytest-cov`, MCP Python SDK, `pyproject.toml`, GitHub Actions.

**Spec:** `docs/superpowers/specs/2026-12-21-agent-qa-mcp-design.md`

## Global Constraints

- Python project support targets pytest.
- Subprocesses use argument lists with `shell=False`.
- Repository access is restricted to an allowed root.
- Test timeout is clamped to 1–300 seconds.
- Captured output is bounded and reports truncation.
- Generated test files never overwrite existing files.
- Daily automation commits only passing, meaningful changes.

---

### Task 1: Project skeleton and package metadata

**Files:**
- Create: `pyproject.toml`
- Create: `src/agent_qa_mcp/__init__.py`
- Create: `src/agent_qa_mcp/models.py`
- Create: `tests/unit/test_models.py`
- Create: `README.md`

**Interfaces:**
- `models.py` exports typed result models for project inspection, test runs, parsed failures, and tool errors.
- `pyproject.toml` exposes the package and test command.

- [ ] Write model tests that construct successful and failed result objects and assert serialized dictionaries contain stable field names.
- [ ] Run `python -m pytest tests/unit/test_models.py -q` and confirm the test fails because the package does not exist.
- [ ] Add the package, dataclasses or Pydantic models, project metadata, and a minimal README with install and test commands.
- [ ] Run the model tests and the full empty test suite.
- [ ] Commit with `feat: create agent qa package skeleton`.

### Task 2: Path validation and execution limits

**Files:**
- Create: `src/agent_qa_mcp/security.py`
- Create: `tests/unit/test_security.py`

**Interfaces:**
- `validate_repository_path(path: str, allowed_root: Path) -> Path`
- `clamp_timeout(timeout_seconds: int | None) -> int`
- `truncate_output(text: str, max_bytes: int) -> tuple[str, bool]`

- [ ] Write tests for valid paths, missing paths, file paths, traversal outside the allowed root, timeout values below and above bounds, and multibyte output truncation.
- [ ] Run the security tests and verify failure.
- [ ] Implement canonical path checks, timeout clamping to 1–300, and UTF-8-safe output truncation with a boolean truncation flag.
- [ ] Run the tests and add a test for a Windows-style path under the fixture root.
- [ ] Commit with `feat: add workspace and process safety helpers`.

### Task 3: Python project inspection

**Files:**
- Create: `src/agent_qa_mcp/project_inspector.py`
- Create: `tests/unit/test_project_inspector.py`
- Create: `tests/fixtures/sample_project/pyproject.toml`
- Create: `tests/fixtures/sample_project/tests/test_sample.py`

**Interfaces:**
- `inspect_project(path: str, allowed_root: Path) -> ProjectInspection`

- [ ] Write tests for a fixture with pytest metadata, discovered test directories, recommended command, and a missing-project warning.
- [ ] Run the inspection tests and verify failure.
- [ ] Implement metadata detection for `pyproject.toml`, `pytest.ini`, `setup.cfg`, and `tox.ini` without executing project code.
- [ ] Run inspection tests and confirm the returned path is canonical.
- [ ] Commit with `feat: inspect python test projects`.

### Task 4: Safe pytest execution

**Files:**
- Create: `src/agent_qa_mcp/pytest_runner.py`
- Create: `tests/unit/test_pytest_runner.py`
- Modify: `tests/fixtures/sample_project/tests/test_sample.py`

**Interfaces:**
- `run_pytest(path: str, selector: str | None, timeout_seconds: int | None, allowed_root: Path) -> TestRunResult`

- [ ] Write tests for a passing selector, a failing selector, timeout handling, unknown selectors, bounded output, and the command arguments passed to `subprocess.run`.
- [ ] Run the runner tests and verify failure.
- [ ] Implement `subprocess.run` with an argument list, `shell=False`, captured text output, timeout handling, and result construction.
- [ ] Run the tests against the fixture project and verify pass, fail, and timeout statuses.
- [ ] Commit with `feat: run pytest with bounded execution`.

### Task 5: Pytest failure parsing

**Files:**
- Create: `src/agent_qa_mcp/failure_parser.py`
- Create: `tests/unit/test_failure_parser.py`
- Create: `tests/fixtures/pytest_failure.txt`

**Interfaces:**
- `parse_test_failure(output: str) -> FailureReport`

- [ ] Write tests for a standard assertion failure, an exception with a source line, multiple failures, and output with no recognizable failure.
- [ ] Run parser tests and verify failure.
- [ ] Implement bounded regex and line-oriented parsing that returns failed node IDs, exception type, location, message, evidence, and unparsed content.
- [ ] Run parser tests and inspect the serialized report for stable fields.
- [ ] Commit with `feat: parse pytest failure evidence`.

### Task 6: Regression test draft writer

**Files:**
- Create: `src/agent_qa_mcp/regression_writer.py`
- Create: `tests/unit/test_regression_writer.py`

**Interfaces:**
- `create_regression_test(path: str, failure: FailureReport, test_module: str, allowed_root: Path) -> RegressionDraft`

- [ ] Write tests for creating a new draft, rejecting traversal, rejecting an existing file, and placing the file under an existing test directory.
- [ ] Run writer tests and verify failure.
- [ ] Implement safe module-name validation, deterministic content generation, exclusive file creation, and a SHA-256 content hash.
- [ ] Run writer tests and open the generated fixture file to verify readable pytest code.
- [ ] Commit with `feat: create safe regression test drafts`.

### Task 7: MCP tool server

**Files:**
- Create: `src/agent_qa_mcp/tools.py`
- Create: `src/agent_qa_mcp/server.py`
- Create: `tests/integration/test_mcp_tools.py`

**Interfaces:**
- `build_server(allowed_root: Path)` returns an MCP server exposing `inspect_project`, `run_tests`, `parse_test_failure`, and `create_regression_test`.

- [ ] Write integration tests that call each tool handler against the fixture project and assert structured JSON-compatible results.
- [ ] Run integration tests and verify failure.
- [ ] Implement tool registration, input validation, domain delegation, and structured error conversion.
- [ ] Add a console entry point that starts the local MCP server over stdio.
- [ ] Run the unit and integration suites together.
- [ ] Commit with `feat: expose agent QA tools over MCP`.

### Task 8: Daily GitHub Actions workflow

**Files:**
- Create: `.github/workflows/ci.yml`
- Create: `.github/workflows/daily-qa.yml`
- Create: `challenges/challenges.yaml`
- Create: `scripts/run_daily_challenge.py`
- Create: `tests/unit/test_daily_challenge.py`

**Interfaces:**
- `scripts/run_daily_challenge.py` selects a deterministic challenge by UTC date, runs the project test command, writes `artifacts/daily-qa-report.md`, and exits nonzero on failed verification.

- [ ] Write tests for deterministic challenge selection, no-op reporting, and report contents.
- [ ] Run challenge tests and verify failure.
- [ ] Implement the challenge manifest, report writer, and no-op behavior without creating empty commits.
- [ ] Add CI on pushes and pull requests with pinned Python setup and pytest.
- [ ] Add daily and manual workflow triggers. Configure commit and push only after passing tests and detecting a diff.
- [ ] Run the workflow script locally and validate both no-op and generated-change paths.
- [ ] Commit with `ci: add daily agent QA challenge workflow`.

### Task 9: Host integration and interview demo documentation

**Files:**
- Create: `docs/integrations/opencode.md`
- Create: `docs/integrations/openclaw.md`
- Create: `docs/demo.md`
- Modify: `README.md`

**Interfaces:**
- Each integration document records the official documentation URL, MCP support status, configuration shape, and a verified invocation or a pending verification note.
- `docs/demo.md` gives the exact commands and expected outputs for the failing-fixture demonstration.

- [ ] Add a documentation checklist and placeholder-free host verification records based on official sources.
- [ ] Run the full test suite and the documented demo commands.
- [ ] Update README with architecture, setup, tool schemas, safety controls, CI behavior, and interview talking points.
- [ ] Commit with `docs: document host integration and demo`.

## Verification before completion

- Run `python -m pytest -q`.
- Run the console server help command.
- Run the fixture acceptance demo from failure to passing regression test.
- Validate both GitHub workflow YAML files and inspect the generated daily report.
- Review `git diff --check` and `git status`.
