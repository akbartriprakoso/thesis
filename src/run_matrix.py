#!/usr/bin/env python3
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

from config import load_yaml


def ordered_experiments(experiments: dict[str, dict]) -> list[str]:
    completed: set[str] = set()
    order: list[str] = []
    while len(completed) < len(experiments):
        progressed = False
        for experiment_id, definition in experiments.items():
            if experiment_id in completed:
                continue
            base = definition.get("base_experiment")
            if base is None or base in completed:
                order.append(experiment_id)
                completed.add(experiment_id)
                progressed = True
        if not progressed:
            raise ValueError("Circular or missing base_experiment dependency detected")
    return order


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run the complete 12-experiment matrix in dependency order."
    )
    parser.add_argument("--project-root", type=Path, default=Path.cwd())
    parser.add_argument("--run-prefix", default="")
    parser.add_argument(
        "--execute",
        action="store_true",
        help="Execute training. Without this flag, only print the commands.",
    )
    parser.add_argument(
        "--start-from",
        help="Start at this experiment ID after reviewing the generated order.",
    )
    args = parser.parse_args()
    project_root = args.project_root.resolve()
    config = load_yaml(project_root / "configs/experiments.yaml")
    experiments = config["experiments"]
    order = ordered_experiments(experiments)
    if args.start_from:
        if args.start_from not in order:
            parser.error(f"Unknown experiment {args.start_from!r}")
        order = order[order.index(args.start_from) :]

    commands = [
        [
            sys.executable,
            str(project_root / "src/train.py"),
            "--project-root",
            str(project_root),
            "--experiment",
            experiment_id,
            "--run-prefix",
            args.run_prefix,
        ]
        for experiment_id in order
    ]
    for command in commands:
        print("+", subprocess.list2cmdline(command), flush=True)
        if args.execute:
            subprocess.run(command, cwd=project_root, check=True)
    if not args.execute:
        print("Dry run only. Re-run with --execute to train the matrix.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
