"""Daily Agent QA challenge generated on 2026-12-22.

Challenge: timeout-upper-bound
"""

from agent_qa_mcp.security import clamp_timeout


def test_daily_timeout_upper_bound():
    assert clamp_timeout(999) == 300
