from agent_qa_mcp.models import (
    FailureReport,
    ProjectInspection,
    RegressionDraft,
    TestRunResult as RunResult,
    ToolError,
)


def test_result_models_serialize_stable_fields():
    inspection = ProjectInspection(path="C:/repo", is_python_project=True, has_pytest_config=True)
    run = RunResult(
        path="C:/repo",
        command=["python", "-m", "pytest"],
        status="passed",
        exit_code=0,
        duration_seconds=0.2,
        stdout="ok",
        stderr="",
    )

    assert inspection.to_dict()["recommended_command"] == ["python", "-m", "pytest"]
    assert run.to_dict()["status"] == "passed"
    assert FailureReport(messages=["assertion failed"]).to_dict()["messages"] == ["assertion failed"]
    assert RegressionDraft(path="x.py", content_hash="hash", content="pass").to_dict()["path"] == "x.py"
    assert ToolError("bad_path", "Invalid path", "Choose a repository path").to_dict()["error_code"] == "bad_path"
