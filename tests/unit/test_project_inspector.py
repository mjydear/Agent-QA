from pathlib import Path

from agent_qa_mcp.project_inspector import inspect_project

FIXTURE = Path(__file__).parents[1] / "fixtures" / "sample_project"


def test_inspect_project_finds_pytest_project_and_tests():
    result = inspect_project(str(FIXTURE), Path(__file__).parents[1])

    assert result.is_python_project is True
    assert result.has_pytest_config is True
    assert result.test_directories == ["tests"]
    assert result.warnings == []


def test_inspect_project_reports_missing_project_markers(tmp_path: Path):
    project = tmp_path / "empty"
    project.mkdir()

    result = inspect_project(str(project), tmp_path)

    assert result.is_python_project is False
    assert "No Python project marker was found" in result.warnings
    assert "No test directory was found" in result.warnings
