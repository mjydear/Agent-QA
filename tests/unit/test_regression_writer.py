from pathlib import Path

import pytest

from agent_qa_mcp.failure_parser import parse_test_failure
from agent_qa_mcp.regression_writer import create_regression_test

FIXTURE = Path(__file__).parents[1] / "fixtures" / "sample_project"
ROOT = Path(__file__).parents[1]


def test_create_regression_test_writes_new_file_and_hash(tmp_path: Path):
    project = tmp_path / "project"
    (project / "tests").mkdir(parents=True)
    failure = parse_test_failure("FAILED tests/test_math.py::test_add - AssertionError: 2 != 3")

    result = create_regression_test(str(project), failure, "math_boundary", tmp_path)

    target = project / "tests" / "test_math_boundary.py"
    assert Path(result.path) == target
    assert target.exists()
    assert len(result.content_hash) == 64
    assert "test_regression_math_boundary" in target.read_text(encoding="utf-8")


def test_create_regression_test_rejects_traversal_and_overwrite(tmp_path: Path):
    project = tmp_path / "project"
    (project / "tests").mkdir(parents=True)
    failure = parse_test_failure("FAILED tests/test_math.py::test_add - AssertionError")

    with pytest.raises(ValueError, match="identifier"):
        create_regression_test(str(project), "../bad", "../bad", tmp_path)  # type: ignore[arg-type]
    create_regression_test(str(project), failure, "existing", tmp_path)
    with pytest.raises(ValueError, match="already exists"):
        create_regression_test(str(project), failure, "existing", tmp_path)


def test_create_regression_test_uses_fixture_test_directory(tmp_path: Path):
    failure = parse_test_failure("FAILED tests/test_sample.py::test_known_failure - AssertionError")

    result = create_regression_test(str(FIXTURE), failure, "generated", ROOT)

    assert Path(result.path).parent == FIXTURE / "tests"
    Path(result.path).unlink()
