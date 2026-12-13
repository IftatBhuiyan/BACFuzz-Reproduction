"""Create a shareable summary from a private BACFuzz final-result file.

The source may contain URLs, request bodies, parameter values, cookies, and SQL
values. This script emits only role labels, reasons, methods, URL paths,
parameter names, and SQL command/table pairs.
"""

from __future__ import annotations

import argparse
import ast
import json
import re
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit


ENTRY_RE = re.compile(
    r"^(?P<proof>\*\*)?(?P<number>\d+)\. \[(?P<role>[^\]]+)\] "
    r"(?P<reason>[^:]+):"
)
SAFE_NAME_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_.:-]{0,127}$")
SQL_PATTERNS = (
    ("UPDATE", re.compile(r"\bUPDATE\s+`?([A-Za-z0-9_]+)", re.IGNORECASE)),
    ("DELETE", re.compile(r"\bDELETE\s+FROM\s+`?([A-Za-z0-9_]+)", re.IGNORECASE)),
    ("INSERT", re.compile(r"\bINSERT\s+INTO\s+`?([A-Za-z0-9_]+)", re.IGNORECASE)),
    ("SELECT", re.compile(r"\bSELECT\b.+?\bFROM\s+`?([A-Za-z0-9_]+)", re.IGNORECASE)),
)


def parameter_names(text: str) -> list[str]:
    try:
        value = ast.literal_eval(text)
    except (SyntaxError, ValueError):
        return ["unparsed"] if text.strip() else []
    if not isinstance(value, (list, tuple, set)):
        return ["unparsed"] if text.strip() else []
    names = sorted(
        item for item in value if isinstance(item, str) and SAFE_NAME_RE.fullmatch(item)
    )
    unknown = any(
        not isinstance(item, str) or not SAFE_NAME_RE.fullmatch(item) for item in value
    )
    if unknown:
        names.append("[redacted]")
    return names


def sanitized_path(url: str) -> str:
    """Emit the URL path while dropping host, credentials, query, and fragment."""
    path = urlsplit(url).path
    if not path.startswith("/") or any(ord(character) < 32 for character in path):
        return "/[redacted]"
    return path


def sql_command_tables(text: str) -> list[dict[str, str]]:
    pairs: set[tuple[str, str]] = set()
    for command, pattern in SQL_PATTERNS:
        pairs.update((command, table) for table in pattern.findall(text))
    return [
        {"command": command, "table": table}
        for command, table in sorted(pairs)
        if SAFE_NAME_RE.fullmatch(table)
    ]


def summarize(path: Path) -> dict[str, object]:
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    candidates: list[dict[str, object]] = []
    for index, line in enumerate(lines):
        match = ENTRY_RE.match(line)
        if not match:
            continue
        fields = line.split(" | ")
        evidence = lines[index + 1] if index + 1 < len(lines) else ""
        candidates.append(
            {
                "number": int(match.group("number")),
                "role": match.group("role"),
                "reason": match.group("reason"),
                "method": fields[3] if len(fields) > 3 else "unknown",
                "path": sanitized_path(fields[4]) if len(fields) > 4 else "unknown",
                "parameter_names": parameter_names(fields[1] if len(fields) > 1 else ""),
                "sql_evidence_present": bool(evidence.strip()),
                "sql_command_tables": sql_command_tables(evidence),
                "verification_proof_marker": bool(match.group("proof")),
            }
        )

    text = "\n".join(lines)
    recap = re.search(r"QUICK RECAP: VULNERABLE URLs = (\d+)", text)
    coverage = re.search(r"LINE COVERAGE: (\d+)", text)
    return {
        "source_file": path.name,
        "source_size_bytes": path.stat().st_size,
        "candidate_entries": len(candidates),
        "deduplicated_vulnerable_elements": int(recap.group(1)) if recap else None,
        "verification_proof_entries": sum(
            bool(candidate["verification_proof_marker"]) for candidate in candidates
        ),
        "line_coverage_entries": int(coverage.group(1)) if coverage else None,
        "roles": dict(Counter(str(candidate["role"]) for candidate in candidates)),
        "reasons": dict(Counter(str(candidate["reason"]) for candidate in candidates)),
        "methods": dict(Counter(str(candidate["method"]) for candidate in candidates)),
        "candidates": candidates,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("final_result", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    payload = json.dumps(summarize(args.final_result), indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.write_text(payload, encoding="utf-8")
    else:
        print(payload, end="")


if __name__ == "__main__":
    main()
