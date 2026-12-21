from agent_qa_mcp.failure_parser import parse_test_failure


def test_parse_test_failure_extracts_pytest_summary_and_exception():
    output = """____________________________ test_add ____________________________
E       AssertionError: 2 != 3
E       assert 2 == 3

FAILED tests/test_math.py::test_add - AssertionError: 2 != 3
"""

    result = parse_test_failure(output)

    assert result.failed_tests == ["tests/test_math.py::test_add"]
    assert result.exception_types == ["AssertionError"]
    assert "2 != 3" in result.messages
    assert "FAILED" in result.evidence


def test_parse_test_failure_preserves_unparsed_output():
    result = parse_test_failure("runner crashed before pytest started")

    assert result.failed_tests == []
    assert result.unparsed == "runner crashed before pytest started"
