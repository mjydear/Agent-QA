"""Daily Agent QA challenge generated on 2026-12-26.

Challenge: utf8-output-preserved
"""

from agent_qa_mcp.security import truncate_output


def test_daily_utf8_output_preserved():
    assert truncate_output('agent', 20) == ('agent', False)
