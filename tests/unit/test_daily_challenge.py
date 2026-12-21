from datetime import date
from pathlib import Path

from scripts.run_daily_challenge import generate_test, load_challenges, select_challenge, write_report

ROOT = Path(__file__).parents[2]


def test_select_challenge_is_deterministic():
    challenges = load_challenges(ROOT / "challenges" / "challenges.yaml")

    assert select_challenge(challenges, date(2026, 12, 21)) == select_challenge(challenges, date(2026, 12, 21))


def test_generate_test_is_noop_when_file_exists(tmp_path: Path):
    challenge = {"id": "sample", "import": "from math import floor", "assertion": "assert floor(1.2) == 1"}

    first = generate_test(tmp_path, date(2026, 12, 21), challenge)
    first_content = first.read_text(encoding="utf-8")
    second = generate_test(tmp_path, date(2026, 12, 21), challenge)

    assert first == second
    assert second.read_text(encoding="utf-8") == first_content


def test_write_report_records_noop_state(tmp_path: Path):
    challenge = {"id": "sample", "import": "from math import floor", "assertion": "assert floor(1.2) == 1"}
    target = Path("tests/generated/test_daily.py")

    write_report(tmp_path / "report.md", date(2026, 12, 21), challenge, target, False, True)

    assert "already present and verified" in (tmp_path / "report.md").read_text(encoding="utf-8")
