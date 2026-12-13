#!/usr/bin/env python3
"""Re-run BACFuzz reference-parameter analysis on saved native corpora.

The script uses the authors' prompt and model wrapper, backs up every target
before changing it, and never prints request URLs, values, bodies or secrets.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import time
from collections import Counter
from pathlib import Path


DEFAULT_TARGETS = (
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


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--project-root",
        type=Path,
        default=Path("/srv/bacfuzz/BACFuzz-Project"),
    )
    parser.add_argument(
        "--run-root", type=Path, default=Path("/srv/bacfuzz/runs")
    )
    parser.add_argument("--targets", nargs="*", default=list(DEFAULT_TARGETS))
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--max-files", type=int)
    parser.add_argument("--retries", type=int, default=3)
    parser.add_argument("--output", type=Path)
    return parser.parse_args()


def request_files(target_dir: Path) -> list[tuple[str, Path]]:
    output: list[tuple[str, Path]] = []
    for role_dir in sorted(path for path in target_dir.iterdir() if path.is_dir()):
        output.extend((role_dir.name, path) for path in sorted(role_dir.glob("*.yaml")))
    return output


def clear_reference_flags(request: object) -> None:
    request.reference_params = []
    for param in request.paramvals:
        param.is_reference = False
        for nested in param.paramvals:
            nested.is_reference = False


def apply_reference_names(request: object, response: str) -> list[str]:
    names = [value.strip() for value in response.strip().split(",") if value.strip()]
    request.reference_params = names
    for param in request.paramvals:
        for nested in param.paramvals:
            if nested.param in names and nested.param and not nested.is_system_param:
                nested.is_reference = True
        if param.param in names and param.param and not param.is_system_param:
            param.is_reference = True
    return sorted(
        {
            nested.param
            for param in request.paramvals
            for nested in param.paramvals
            if nested.is_reference
        }
        | {
            param.param
            for param in request.paramvals
            if param.is_reference
        }
    )


def main() -> int:
    args = parse_args()
    if not args.dry_run and not os.environ.get("DEEPSEEK_API_KEY"):
        print("DEEPSEEK_API_KEY is not set", file=sys.stderr)
        return 2

    upstream = args.project_root / ".upstream" / "BACFuzz" / "bacfuzz"
    fuzzer_dir = upstream / "fuzzer"
    attack_root = upstream / "attack_surface"
    sys.path.insert(0, str(fuzzer_dir))
    os.chdir(fuzzer_dir)

    from AICaller import AICaller, build_param_filtering_prompt
    from HTTPRequest import convert_request_to_yaml, convert_yaml_file_to_request
    from config import config

    config.load_config(str(upstream / "configs" / "config-general.yaml"))

    stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    run_dir = args.run_root / f"deepseek-reanalysis-{stamp}"
    if not args.dry_run:
        run_dir.mkdir(parents=True, exist_ok=False)
        (args.run_root / "current-deepseek-reanalysis.txt").write_text(
            f"{run_dir}\n", encoding="utf-8"
        )

    total_files = 0
    eligible_files = 0
    analyzed_files = 0
    failed_files = 0
    files_with_references = 0
    reference_name_counts: Counter[str] = Counter()
    per_target: dict[str, dict[str, object]] = {}

    for target in args.targets:
        config.data["PROJECT_NAME"] = target
        target_dir = attack_root / target
        if not target_dir.is_dir():
            per_target[target] = {"status": "missing_corpus"}
            continue

        files = request_files(target_dir)
        if args.max_files is not None:
            files = files[: max(0, args.max_files - total_files)]
        total_files += len(files)
        target_eligible = 0
        target_analyzed = 0
        target_failed = 0
        target_refs = 0

        if not args.dry_run:
            shutil.copytree(target_dir, run_dir / "backup" / target)

        for role, path in files:
            request = convert_yaml_file_to_request(str(path))
            if request.num_sysgen <= 0:
                continue
            eligible_files += 1
            target_eligible += 1
            if args.dry_run:
                continue

            prompt = build_param_filtering_prompt(request)
            response = None
            last_error = ""
            for attempt in range(1, args.retries + 1):
                try:
                    caller = AICaller(config.AIModel, "test-api")
                    response, _, _ = caller.call_model(prompt, max_tokens=4096)
                    if response is not None:
                        break
                    last_error = "model returned no response"
                except Exception as error:  # logged without request contents
                    last_error = f"{type(error).__name__}: {error}"
                time.sleep(min(2**attempt, 8))

            if response is None:
                failed_files += 1
                target_failed += 1
                with (run_dir / "failures.jsonl").open("a", encoding="utf-8") as file:
                    file.write(
                        json.dumps(
                            {
                                "target": target,
                                "role": role,
                                "file": path.name,
                                "error": last_error,
                            },
                            sort_keys=True,
                        )
                        + "\n"
                    )
                continue

            clear_reference_flags(request)
            reference_names = apply_reference_names(request, response)
            temporary = path.with_suffix(path.suffix + ".tmp")
            temporary.write_text(convert_request_to_yaml(request), encoding="utf-8")
            os.replace(temporary, path)
            analyzed_files += 1
            target_analyzed += 1
            if reference_names:
                files_with_references += 1
                target_refs += 1
                reference_name_counts.update(reference_names)

            with (run_dir / "completed.jsonl").open("a", encoding="utf-8") as file:
                file.write(
                    json.dumps(
                        {
                            "target": target,
                            "role": role,
                            "file": path.name,
                            "reference_parameter_count": len(reference_names),
                        },
                        sort_keys=True,
                    )
                    + "\n"
                )

        per_target[target] = {
            "status": "dry_run" if args.dry_run else "complete",
            "request_files": len(files),
            "eligible_files": target_eligible,
            "analyzed_files": target_analyzed,
            "failed_files": target_failed,
            "files_with_references": target_refs,
        }

        if args.max_files is not None and total_files >= args.max_files:
            break

    summary = {
        "dry_run": args.dry_run,
        "targets_requested": args.targets,
        "request_files": total_files,
        "eligible_files": eligible_files,
        "analyzed_files": analyzed_files,
        "failed_files": failed_files,
        "files_with_references": files_with_references,
        "reference_parameter_occurrences": sum(reference_name_counts.values()),
        "per_target": per_target,
    }
    print(json.dumps(summary, indent=2, sort_keys=True))
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(
            json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
    if not args.dry_run:
        (run_dir / "summary.json").write_text(
            json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
        os.chmod(run_dir, 0o2770)
    return 1 if failed_files else 0


if __name__ == "__main__":
    raise SystemExit(main())

