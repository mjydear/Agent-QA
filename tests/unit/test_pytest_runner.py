from pathlib import Path

from agent_qa_mcp.pytest_runner import run_pytest

FIXTURE = Path(__file__).parents[1] / "fixtures" / "sample_project"
ROOT = Path(__file__).parents[1]


def test_run_pytest_returns_passed_result():
    result = run_pytest(str(FIXTURE), "tests/test_sample.py::test_add", 30, ROOT)

    assert result.status == "passed"
    assert result.exit_code == 0
    assert result.command[-1].endswith("test_add")


def test_run_pytest_returns_failure_evidence():
    result = run_pytest(str(FIXTURE), "tests/test_sample.py::test_known_failure", 30, ROOT)

    assert result.status == "failed"
    assert result.exit_code != 0
    assert "assert" in result.stdout.lower()


def test_run_pytest_rejects_selector_that_is_too_long():
    import pytest

    with pytest.raises(ValueError, match="too long"):
        run_pytest(str(FIXTURE), "x" * 501, 30, ROOT)
