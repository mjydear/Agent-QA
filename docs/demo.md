# Acceptance demo

Run these commands from `E:\agentQA` after installation.

## Run the deliberately failing fixture

```powershell
$env:PYTHONPATH = "src"
python -m pytest tests/fixtures/sample_project/tests/test_sample.py::test_known_failure -q
```

The command fails with an assertion error. The fixture is excluded from the repository's default test discovery so the project suite remains green.

## Run the daily challenge

```powershell
$env:PYTHONPATH = "src"
python scripts/run_daily_challenge.py --date 2026-12-21
python -m pytest -q
Get-Content artifacts/daily-qa-report.md
```

The challenge creates a deterministic test under `tests/generated` and writes a report under `artifacts`. The report directory is ignored by Git.

## Start the server

```powershell
$env:PYTHONPATH = "src"
python -m agent_qa_mcp.server --allowed-root E:\agentQA
```

Configure an MCP host to launch the command over stdio. The host can then call the four tools listed in the README.
