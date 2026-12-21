# Agent QA MCP Plugin Design Specification

**Date:** 2026-12-21
**Status:** Approved
**Scope:** First portfolio-ready MVP for an Agent plugin that automates Python test execution and failure diagnosis.

## Goal

Build a local MCP server named `agent-qa-mcp` that gives an Agent reliable tools for inspecting a Python repository, running pytest, parsing failures, and drafting regression tests. A GitHub Actions workflow will run a real daily quality task and commit only meaningful, passing changes.

## User problem

Agents can generate code but often need help finding the correct test command, reducing long failure logs to actionable evidence, and proving that a regression test reproduces a bug. Giving an Agent unrestricted shell access also makes test execution hard to audit.

## MVP tools

- `inspect_project(path)` discovers Python project metadata, pytest configuration, test directories, and a recommended command.
- `run_tests(path, selector, timeout_seconds)` runs pytest with bounded execution and returns structured status, exit code, duration, and bounded output.
- `parse_test_failure(output)` extracts failed node IDs, exception types, source locations, messages, and evidence while preserving unparsed output.
- `create_regression_test(path, failure_context, test_module)` writes a new test draft inside the repository test directory and never overwrites an existing file.

## Safety requirements

- Validate repository paths against an allowed root.
- Run subprocesses with argument lists and `shell=False`.
- Clamp test timeouts to 1–300 seconds.
- Bound captured stdout and stderr and report truncation.
- Do not copy secrets into logs or generated tests.
- Reject path traversal and existing-file overwrites.
- Return structured error codes, messages, and remediation hints.

## Daily workflow

A scheduled GitHub Actions workflow runs tests, selects a deterministic challenge, writes a report, and creates a commit only when a new generated test passes formatting and pytest and produces a tracked diff. Failed or no-op runs produce reports without commits.

## Integration decision

MCP is the stable plugin interface. OpenCode and OpenClaw are host compatibility targets and will be documented only after an official configuration and successful invocation are verified. The core project remains host-neutral.

## Acceptance demo

A deliberately failing fixture is tested, its failure is parsed, a regression test draft is created, and pytest is run again. The final output shows the original failure, generated test path, and passing verification.
