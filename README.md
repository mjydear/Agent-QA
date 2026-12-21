# Agent QA MCP

An MCP server that gives coding agents bounded pytest execution, failure parsing, and regression-test drafting tools.

## Development

```powershell
python -m pip install -e ".[test]"
python -m pytest -q
```

The first release targets Python projects that use pytest. See the design specification and implementation plan under `docs/superpowers/` for the project scope and milestones.
