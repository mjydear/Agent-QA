"""Daily Agent QA challenge generated on 2026-12-21.

Challenge: timeout-lower-bound
"""

from agent_qa_mcp.security import clamp_timeout


def test_daily_timeout_lower_bound():
    assert clamp_timeout(0) == 1
