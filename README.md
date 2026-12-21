# Agent QA MCP

`agent-qa-mcp` is a local MCP server for reliable pytest work by coding agents. It targets Python repositories and gives an Agent structured test evidence behind bounded process execution.

## Install and test

```powershell
python -m pip install -e ".[test]"
python -m pytest -q
```

The test suite covers project inspection, passing and failing pytest runs, timeout and output limits, failure parsing, safe regression-file creation, MCP tool calls, and daily challenge generation.

## Start the MCP server

```powershell
$env:PYTHONPATH = "src"
python -m agent_qa_mcp.server --allowed-root E:\agentQA
```

The server uses stdio transport. Configure a host to launch this command and pass a repository path under the allowed root to each tool.

## Tools

- `inspect_project(path)` discovers Python project markers, pytest configuration, and test directories.
- `run_tests(path, selector, timeout_seconds)` runs pytest with a bounded timeout and bounded output.
- `parse_test_failure(output)` returns failed node IDs, exception types, source locations, messages, and evidence.
- `create_regression_test(path, failure_context, test_module)` creates a new test draft and refuses traversal or overwrites.

## Safety controls

- Repository paths are canonicalized and restricted to the configured allowed root.
- Subprocesses receive an argument list and use `shell=False`.
- Test timeouts are clamped to 1–300 seconds.
- stdout and stderr are truncated at a fixed byte limit and report truncation.
- Generated files use exclusive creation and never replace an existing file.

## Daily GitHub Actions task

`.github/workflows/daily-qa.yml` runs at 02:17 UTC and can also be started manually. It selects a deterministic challenge from `challenges/challenges.yaml`, creates one regression test under `tests/generated`, runs the full suite, and commits only when the new test passes. A repeated run for the same date is a no-op. Failed runs do not push a commit.

The workflow uses `github-actions[bot]` for commits and requires repository Actions write access.

## Demo and interview summary

Follow [`docs/demo.md`](docs/demo.md) for the failure-to-verification flow. Host-specific notes are under `docs/integrations`.

I built a Python and pytest focused MCP plugin for Agent QA. It inspects a repository, runs tests with process limits, extracts structured failure evidence, and drafts regression tests without overwriting user files. I added unit and integration tests plus a scheduled GitHub Actions challenge that commits only verified coverage changes. The MCP transport is separate from the test domain so a host can change without rewriting the safety and testing logic.
