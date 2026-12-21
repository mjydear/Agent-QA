"""Run one deterministic daily QA challenge and write an auditable report."""

import argparse
from datetime import date, datetime, timezone
import json
from pathlib import Path
import re
import subprocess
import sys
from typing import Any

_CHALLENGE_ID = re.compile(r"^[a-z0-9-]+$")


def load_challenges(manifest_path: Path) -> list[dict[str, str]]:
    challenges = json.loads(manifest_path.read_text(encoding="utf-8"))
    if not isinstance(challenges, list) or not challenges:
        raise ValueError("challenge manifest must contain a non-empty list")
    required = {"id", "import", "assertion"}
    for challenge in challenges:
        if not isinstance(challenge, dict) or not required.issubset(challenge):
            raise ValueError("each challenge needs id, import, and assertion")
        if not _CHALLENGE_ID.fullmatch(str(challenge["id"])):
            raise ValueError("challenge id contains unsupported characters")
    return [{key: str(value) for key, value in challenge.items()} for challenge in challenges]


def select_challenge(challenges: list[dict[str, str]], run_date: date) -> dict[str, str]:
    index = run_date.toordinal() % len(challenges)
    return challenges[index]


def generate_test(repo_root: Path, run_date: date, challenge: dict[str, str]) -> Path:
    target_dir = repo_root / "tests" / "generated"
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / f"test_daily_{run_date.isoformat()}_{challenge['id'].replace('-', '_')}.py"
    if target.exists():
        return target
    content = (
        '"""Daily Agent QA challenge generated on '
        f"{run_date.isoformat()}.\n\n"
        f"Challenge: {challenge['id']}\n"
        '"""\n\n'
        f"{challenge['import']}\n\n\n"
        f"def test_daily_{challenge['id'].replace('-', '_')}():\n"
        f"    {challenge['assertion']}\n"
    )
    target.write_text(content, encoding="utf-8", newline="\n")
    return target


def write_report(
    report_path: Path,
    run_date: date,
    challenge: dict[str, str],
    target: Path,
    generated: bool,
    test_passed: bool,
) -> None:
    report_path.parent.mkdir(parents=True, exist_ok=True)
    state = "generated and verified" if generated and test_passed else "already present and verified" if test_passed else "generated but verification failed"
    report_path.write_text(
        "\n".join(
            [
                "# Daily Agent QA report",
                "",
                f"- UTC date: {run_date.isoformat()}",
                f"- Challenge: {challenge['id']}",
                f"- Test file: {target.as_posix()}",
                f"- Result: {state}",
                "",
                "The workflow commits only when a new verified test file exists.",
            ]
        )
        + "\n",
        encoding="utf-8",
        newline="\n",
    )


def run_challenge(repo_root: Path, run_date: date) -> tuple[Path, bool, bool]:
    challenge = select_challenge(load_challenges(repo_root / "challenges" / "challenges.yaml"), run_date)
    target_path = repo_root / "tests" / "generated" / f"test_daily_{run_date.isoformat()}_{challenge['id'].replace('-', '_')}.py"
    generated = not target_path.exists()
    target = generate_test(repo_root, run_date, challenge)
    completed = subprocess.run(
        [sys.executable, "-m", "pytest", str(target), "-q"],
        cwd=repo_root,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        shell=False,
        check=False,
    )
    passed = completed.returncode == 0
    write_report(repo_root / "artifacts" / "daily-qa-report.md", run_date, challenge, target.relative_to(repo_root), generated, passed)
    if not passed:
        sys.stderr.write(completed.stdout + completed.stderr)
    return target, generated, passed


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the deterministic daily Agent QA challenge.")
    parser.add_argument("--date", help="UTC date in YYYY-MM-DD format, defaults to today")
    args = parser.parse_args()
    run_date = date.fromisoformat(args.date) if args.date else datetime.now(timezone.utc).date()
    _, _, passed = run_challenge(Path.cwd(), run_date)
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())

