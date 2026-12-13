#!/usr/bin/env python3
"""Aggregate the latest sanitized DeepSeek checker summaries per target."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path


TARGETS = (
    "CVE_2023_43663",
    "CVE_2023_46449",
    "CVE_2024_3139",
    "CVE_2024_40480",
    "CVE_2024_55232",
    "CVE_2024_7658",
    "CVE_2024_9082",
    "CVE_2025_0802",
    "CVE_2025_0843",
    "CVE_2025_3537",
)


def latest_summary(run_root: Path, target: str) -> tuple[Path, dict[str, object]]:
    candidates = sorted(
        run_root.glob(f"{target}-deepseek-*/summary.json"),
        key=lambda path: path.parent.name,
    )
    if not candidates:
        raise FileNotFoundError(f"no DeepSeek checker summary for {target}")
    path = candidates[-1]
    return path, json.loads(path.read_text(encoding="utf-8"))


def aggregate(run_root: Path) -> dict[str, object]:
    targets: dict[str, object] = {}
    reason_totals: Counter[str] = Counter()
    candidate_total = 0
    tracebacks_total = 0

    for target in TARGETS:
        summary_path, summary = latest_summary(run_root, target)
        run_dir = summary_path.parent
        tracebacks = int((run_dir / "checker-tracebacks.txt").read_text().strip() or 0)
        exit_status = int((run_dir / "checker-exit.txt").read_text().strip())
        entry = {
            "run_directory": str(run_dir),
            "checker_exit": exit_status,
            "checker_tracebacks": tracebacks,
            "candidate_entries": summary["candidate_entries"],
            "reasons": summary["reasons"],
            "roles": summary["roles"],
            "methods": summary["methods"],
            "candidates": summary["candidates"],
        }
        targets[target] = entry
        candidate_total += int(summary["candidate_entries"])
        tracebacks_total += tracebacks
        reason_totals.update(summary["reasons"])

    return {
        "scope": "latest DeepSeek-reanalysed checker-only run for each supplied CVE target",
        "target_count": len(targets),
        "candidate_entries": candidate_total,
        "reasons": dict(reason_totals),
        "checker_tracebacks": tracebacks_total,
        "targets": targets,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-root", type=Path, default=Path("/srv/bacfuzz/runs"))
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    rendered = json.dumps(aggregate(args.run_root), indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")


if __name__ == "__main__":
    main()
