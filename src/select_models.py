#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Select the best validation checkpoint per backbone without reading test results."
    )
    parser.add_argument("--runs", type=Path, default=Path("runs"))
    parser.add_argument(
        "--output", type=Path, default=Path("reports/selected_validation_models.json")
    )
    args = parser.parse_args()
    candidates: dict[str, list[dict]] = defaultdict(list)
    for run_json_path in sorted(args.runs.glob("*/run.json")):
        selection_path = run_json_path.parent / "selection.json"
        if not selection_path.is_file():
            continue
        run = json.loads(run_json_path.read_text(encoding="utf-8"))
        selection = json.loads(selection_path.read_text(encoding="utf-8"))
        if run.get("status") != "completed":
            continue
        candidates[run["backbone"]].append({**selection, "run_dir": str(run_json_path.parent)})
    if not candidates:
        raise ValueError("No completed validation selections were found")

    selected = {}
    for backbone, records in sorted(candidates.items()):
        selected[backbone] = max(
            records,
            key=lambda record: (
                record["val_macro_f1"],
                record["val_recall_diseased"],
                record["experiment_id"],
            ),
        )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(selected, indent=2) + "\n", encoding="utf-8")
    with args.output.with_suffix(".csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(
            stream,
            fieldnames=[
                "backbone",
                "experiment_id",
                "val_macro_f1",
                "val_recall_diseased",
                "best_epoch",
                "run_dir",
                "checkpoint",
            ],
        )
        writer.writeheader()
        for backbone, record in selected.items():
            writer.writerow(
                {
                    "backbone": backbone,
                    "experiment_id": record["experiment_id"],
                    "val_macro_f1": record["val_macro_f1"],
                    "val_recall_diseased": record["val_recall_diseased"],
                    "best_epoch": record["best_epoch"],
                    "run_dir": record["run_dir"],
                    "checkpoint": record["checkpoint"],
                }
            )
    print(json.dumps(selected, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
