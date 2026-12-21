"""Extract bounded evidence from common pytest failure output."""

import re

from .models import FailureReport

_FAILED_LINE = re.compile(r"^FAILED\s+([^\s]+)(?:\s+-\s+(.+))?$", re.MULTILINE)
_LOCATION_LINE = re.compile(r"^([^\s].*?\.py:\d+)(?::|$)", re.MULTILINE)
_EXCEPTION_LINE = re.compile(r"^E\s+([A-Za-z_][\w.]*)(?::\s*(.*))?$", re.MULTILINE)


def parse_test_failure(output: str) -> FailureReport:
    failed_matches = list(_FAILED_LINE.finditer(output))
    failed_tests = [match.group(1) for match in failed_matches]
    messages = [match.group(2) for match in failed_matches if match.group(2)]
    exception_types: list[str] = []
    for match in _EXCEPTION_LINE.finditer(output):
        exception_types.append(match.group(1))
        if match.group(2):
            messages.append(match.group(2).strip())
    locations = [match.group(1) for match in _LOCATION_LINE.finditer(output)]
    evidence_lines = [line for line in output.splitlines() if line.startswith("E ") or line.startswith("FAILED")]
    evidence = "\n".join(evidence_lines[:40])
    unparsed = "" if failed_tests or exception_types else output[-4_000:]
    return FailureReport(
        failed_tests=list(dict.fromkeys(failed_tests)),
        exception_types=list(dict.fromkeys(exception_types)),
        locations=list(dict.fromkeys(locations)),
        messages=list(dict.fromkeys(messages)),
        evidence=evidence,
        unparsed=unparsed,
    )
