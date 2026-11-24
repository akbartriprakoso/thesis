#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
import json
import random
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


SPLITS = ("train", "validation", "test")


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def partition_groups(
    groups: list[tuple[str, int]],
    target_counts: dict[str, float],
    seed: int,
) -> dict[str, str]:
    shuffled = list(groups)
    random.Random(seed).shuffle(shuffled)
    split_indices = range(len(SPLITS))
    best_key: tuple[Any, ...] | None = None
    best_assignment: tuple[int, ...] | None = None

    for assignment in itertools.product(split_indices, repeat=len(shuffled)):
        split_counts = Counter(
            {
                split: sum(
                    count
                    for group_index, (_, count) in enumerate(shuffled)
                    if assignment[group_index] == split_index
                )
                for split_index, split in enumerate(SPLITS)
            }
        )
        if any(split_counts[split] == 0 for split in SPLITS):
            continue
        deviations = tuple(
            abs(split_counts[split] - target_counts[split]) for split in SPLITS
        )
        key = (
            sum(deviation**2 for deviation in deviations),
            sum(deviations),
            assignment,
        )
        if best_key is None or key < best_key:
            best_key = key
            best_assignment = assignment

    if best_assignment is None:
        raise ValueError("At least three non-empty source groups are required.")
    return {
        group: SPLITS[best_assignment[index]]
        for index, (group, _) in enumerate(shuffled)
    }


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description="Freeze a group-safe train/validation/test split.")
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--exclusions", type=Path)
    parser.add_argument("--output", type=Path, default=Path("data/manifest_final.csv"))
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--train-ratio", type=float, default=0.70)
    parser.add_argument("--validation-ratio", type=float, default=0.15)
    parser.add_argument("--test-ratio", type=float, default=0.15)
    args = parser.parse_args()

    ratios = {
        "train": args.train_ratio,
        "validation": args.validation_ratio,
        "test": args.test_ratio,
    }
    if abs(sum(ratios.values()) - 1.0) > 1e-9 or any(ratio <= 0 for ratio in ratios.values()):
        parser.error("split ratios must be positive and sum to 1.0")

    exclusions: dict[str, str] = {}
    if args.exclusions and args.exclusions.exists():
        for row in read_csv(args.exclusions):
            if row.get("action") == "exclude":
                exclusions[row["relative_path"]] = row.get("reason", "")

    rows = read_csv(args.manifest)
    eligible = [
        row
        for row in rows
        if row.get("status") == "valid"
        and row.get("label")
        and row.get("source_group_id")
        and row["relative_path"] not in exclusions
    ]
    if not eligible:
        parser.error("manifest contains no eligible valid images")

    group_labels: dict[str, set[str]] = defaultdict(set)
    groups_by_label: dict[str, Counter[str]] = defaultdict(Counter)
    for row in eligible:
        group = row["source_group_id"]
        group_labels[group].add(row["label"])
        groups_by_label[row["label"]][group] += 1

    mixed_groups = {group: labels for group, labels in group_labels.items() if len(labels) != 1}
    if mixed_groups:
        raise ValueError(f"source groups contain multiple labels: {mixed_groups}")

    assignments: dict[str, str] = {}
    for label, counts in sorted(groups_by_label.items()):
        target_counts = {
            split: sum(counts.values()) * ratio for split, ratio in ratios.items()
        }
        label_seed = args.seed + sum(label.encode("utf-8"))
        assignments.update(
            partition_groups(list(counts.items()), target_counts, label_seed)
        )

    for row in eligible:
        row["split"] = assignments[row["source_group_id"]]
        row["excluded"] = "false"
        row["exclusion_reason"] = ""

    args.output.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = list(eligible[0].keys())
    with args.output.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(eligible)

    split_by_label = {
        label: Counter(row["split"] for row in eligible if row["label"] == label)
        for label in sorted(groups_by_label)
    }
    split_counts = Counter(row["split"] for row in eligible)
    group_splits: dict[str, set[str]] = defaultdict(set)
    for row in eligible:
        group_splits[row["source_group_id"]].add(row["split"])
    if any(len(splits) != 1 for splits in group_splits.values()):
        raise ValueError("group leakage detected in generated split")

    summary = {
        "manifest_sha256": sha256_file(args.manifest),
        "seed": args.seed,
        "ratios": ratios,
        "eligible_image_count": len(eligible),
        "excluded_image_count": len(rows) - len(eligible),
        "split_counts": dict(split_counts),
        "split_by_label": {
            label: dict(counts) for label, counts in sorted(split_by_label.items())
        },
        "group_assignments": dict(sorted(assignments.items())),
    }
    summary_path = args.output.with_suffix(args.output.suffix + ".meta.json")
    summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    print(f"Frozen manifest: {args.output.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
