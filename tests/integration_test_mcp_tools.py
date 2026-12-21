import asyncio
from pathlib import Path

from agent_qa_mcp.server import build_server

ROOT = Path(__file__).parents[1]
FIXTURE = ROOT / "tests" / "fixtures" / "sample_project"


def test_server_registers_all_tools_and_runs_inspection():
    server = build_server(ROOT)
    tools = asyncio.run(server.list_tools())
    names = {tool.name for tool in tools}

    assert names == {"inspect_project", "run_tests", "parse_test_failure", "create_regression_test"}
    _, result = asyncio.run(server.call_tool("inspect_project", {"path": str(FIXTURE)}))
    assert result["is_python_project"] is True
    assert result["test_directories"] == ["tests"]


def test_server_returns_structured_error_for_outside_path():
    server = build_server(ROOT)

    _, result = asyncio.run(server.call_tool("inspect_project", {"path": str(ROOT.parent)}))

    assert result["error_code"] == "invalid_input"
