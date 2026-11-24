#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import imagehash
from PIL import Image, UnidentifiedImageError


IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def infer_label(relative_path: Path) -> str | None:
    segments = [part.casefold() for part in relative_path.parts]
    if any("sehat" in part or part == "healthy" for part in segments):
        return "healthy"
    if any("sakit" in part or part == "diseased" for part in segments):
        return "diseased"
    return None


def source_group_id(relative_path: Path, label: str) -> str:
    label_index = next(
        index
        for index, part in enumerate(relative_path.parts)
        if ("sehat" in part.casefold() and label == "healthy")
        or ("sakit" in part.casefold() and label == "diseased")
        or (part.casefold() == label)
    )
    group_parts = relative_path.parts[label_index + 1 : -1]
    group = "/".join(group_parts) if group_parts else "(ungrouped)"
    return f"{label}::{group}"


def photo_group_id(relative_path: Path) -> str:
    stem = relative_path.stem.strip()
    normalized = re.sub(r"(?:\s+(?:[A-Z]|\d+))+$", "", stem, flags=re.IGNORECASE)
    return normalized


def write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, Any]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def audit_images(input_root: Path) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    manifest: list[dict[str, Any]] = []
    errors: list[dict[str, Any]] = []
    paths = sorted(
        path for path in input_root.rglob("*") if path.is_file() and path.suffix.casefold() in IMAGE_EXTENSIONS
    )

    for index, path in enumerate(paths, start=1):
        relative_path = path.relative_to(input_root)
        label = infer_label(relative_path)
        row: dict[str, Any] = {
            "image_id": f"img_{index:05d}",
            "relative_path": relative_path.as_posix(),
            "label": label or "",
            "source_group_id": source_group_id(relative_path, label) if label else "",
            "photo_group_id": photo_group_id(relative_path),
            "file_format": path.suffix.casefold().removeprefix("."),
            "size_bytes": path.stat().st_size,
            "sha256": sha256_file(path),
            "width": "",
            "height": "",
            "mode": "",
            "phash": "",
            "status": "valid",
            "error": "",
        }
        try:
            with Image.open(path) as image:
                image.load()
                row["width"] = image.width
                row["height"] = image.height
                row["mode"] = image.mode
                row["phash"] = str(imagehash.phash(image.convert("RGB"), hash_size=8))
        except (UnidentifiedImageError, OSError, ValueError) as exc:
            row["status"] = "corrupt"
            row["error"] = f"{type(exc).__name__}: {exc}"
            errors.append(
                {
                    "relative_path": row["relative_path"],
                    "reason": row["error"],
                    "action": "exclude",
                }
            )

        if not label:
            row["status"] = "invalid_label"
            row["error"] = "No healthy/diseased class could be inferred from the path"
            errors.append(
                {
                    "relative_path": row["relative_path"],
                    "reason": row["error"],
                    "action": "manual_review",
                }
            )
        manifest.append(row)
    return manifest, errors


def exact_duplicates(manifest: list[dict[str, Any]]) -> list[dict[str, Any]]:
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in manifest:
        groups[row["sha256"]].append(row)
    result = []
    duplicate_id = 0
    for sha256, rows in sorted(groups.items()):
        if len(rows) < 2:
            continue
        duplicate_id += 1
        for row in rows:
            result.append(
                {
                    "duplicate_set_id": f"exact_{duplicate_id:04d}",
                    "sha256": sha256,
                    "image_id": row["image_id"],
                    "relative_path": row["relative_path"],
                    "label": row["label"],
                    "review_status": "pending",
                    "recommended_action": "review_then_exclude_redundant_copies",
                }
            )
    return result


def near_duplicates(
    manifest: list[dict[str, Any]], threshold: int
) -> list[dict[str, Any]]:
    valid = [row for row in manifest if row["status"] == "valid" and row["phash"]]
    candidates: list[dict[str, Any]] = []
    pair_id = 0
    for left_index, left in enumerate(valid):
        left_hash = imagehash.hex_to_hash(left["phash"])
        for right in valid[left_index + 1 :]:
            distance = left_hash - imagehash.hex_to_hash(right["phash"])
            if distance > threshold:
                continue
            pair_id += 1
            candidates.append(
                {
                    "candidate_pair_id": f"near_{pair_id:05d}",
                    "image_a_id": left["image_id"],
                    "image_b_id": right["image_id"],
                    "relative_path_a": left["relative_path"],
                    "relative_path_b": right["relative_path"],
                    "label_a": left["label"],
                    "label_b": right["label"],
                    "hamming_distance": distance,
                    "sha256_equal": str(left["sha256"] == right["sha256"]).lower(),
                    "same_source_group": str(
                        left["source_group_id"] == right["source_group_id"]
                    ).lower(),
                    "same_photo_group": str(
                        left["photo_group_id"] == right["photo_group_id"]
                    ).lower(),
                    "review_status": "pending",
                    "recommended_action": "visual_review",
                }
            )
    return candidates


def build_report(
    manifest: list[dict[str, Any]],
    exact: list[dict[str, Any]],
    near: list[dict[str, Any]],
    input_root: Path,
    threshold: int,
) -> str:
    valid = [row for row in manifest if row["status"] == "valid"]
    label_counts = Counter(row["label"] for row in valid)
    status_counts = Counter(row["status"] for row in manifest)
    group_counts = Counter(row["source_group_id"] for row in valid)
    dimensions = Counter((row["width"], row["height"]) for row in valid)
    formats = Counter(row["file_format"] for row in valid)
    group_rows = "\n".join(
        f"| {group} | {count} |" for group, count in sorted(group_counts.items())
    )
    dimension_rows = "\n".join(
        f"| {width} × {height} | {count} |"
        for (width, height), count in dimensions.most_common()
    )

    return f"""# Dataset Audit Report

## Identity

- Input: `{input_root}`
- Image files discovered: **{len(manifest)}**
- Valid images: **{len(valid)}**
- Corrupt or otherwise invalid images: **{sum(value for key, value in status_counts.items() if key != 'valid')}**
- Source labels: **{dict(sorted(label_counts.items()))}**
- pHash threshold for near-duplicate candidates: **{threshold} / 64**

## Status

| Status | Count |
|---|---:|
{chr(10).join(f'| {status} | {count} |' for status, count in sorted(status_counts.items()))}

## Formats

| Format | Count |
|---|---:|
{chr(10).join(f'| {file_format} | {count} |' for file_format, count in sorted(formats.items()))}

## Dimensions

| Dimensions | Count |
|---|---:|
{dimension_rows}

## Source groups

These folder groups are kept intact by `freeze_split.py`. The folder structure is treated as evidence of collection batches, not as proof that every crop within a folder originates from an independent leaf.

| Source group | Valid images |
|---|---:|
{group_rows}

## Duplicate findings

- Exact duplicate SHA-256 sets/files: **{len({row['duplicate_set_id'] for row in exact})} / {len(exact)}**
- Near-duplicate candidate pairs: **{len(near)}**

No duplicate has been excluded automatically. Review `exact_duplicates.csv` and `near_duplicate_candidates.csv` visually before updating `exclusions.csv`.

## Limitations

1. The dataset's class folders provide labels, but this audit does not independently validate biological correctness.
2. `photo_group_id` normalizes common filename suffixes such as ` A`, ` B`, and numeric copies. It is a candidate identifier only.
3. `source_group_id` uses the first folder below the class directory. Keeping these groups intact is conservative and reduces known folder-level leakage.
4. Near-duplicate pHash matches are candidates, not confirmed duplicate photographs.
5. The test split must remain frozen after generation and must not be used for model selection.
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit the oil-palm leaf dataset.")
    parser.add_argument("--input", type=Path, required=True, help="Extracted dataset root")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/audit"),
        help="Directory for audit artifacts",
    )
    parser.add_argument(
        "--source-archive",
        type=Path,
        help="Original dataset archive whose identity should be recorded",
    )
    parser.add_argument("--near-threshold", type=int, default=6)
    args = parser.parse_args()

    input_root = args.input.resolve()
    if not input_root.is_dir():
        parser.error(f"input directory does not exist: {input_root}")
    if args.near_threshold < 0 or args.near_threshold > 64:
        parser.error("near-threshold must be between 0 and 64")

    args.output.mkdir(parents=True, exist_ok=True)
    manifest, exclusions = audit_images(input_root)
    exact = exact_duplicates(manifest)
    near = near_duplicates(manifest, args.near_threshold)

    manifest_fields = [
        "image_id",
        "relative_path",
        "label",
        "source_group_id",
        "photo_group_id",
        "file_format",
        "size_bytes",
        "sha256",
        "width",
        "height",
        "mode",
        "phash",
        "status",
        "error",
    ]
    write_csv(args.output / "manifest_raw.csv", manifest_fields, manifest)
    write_csv(
        args.output / "exclusions.csv",
        ["relative_path", "reason", "action"],
        exclusions,
    )
    write_csv(
        args.output / "exact_duplicates.csv",
        [
            "duplicate_set_id",
            "sha256",
            "image_id",
            "relative_path",
            "label",
            "review_status",
            "recommended_action",
        ],
        exact,
    )
    write_csv(
        args.output / "near_duplicate_candidates.csv",
        [
            "candidate_pair_id",
            "image_a_id",
            "image_b_id",
            "relative_path_a",
            "relative_path_b",
            "label_a",
            "label_b",
            "hamming_distance",
            "sha256_equal",
            "same_source_group",
            "same_photo_group",
            "review_status",
            "recommended_action",
        ],
        near,
    )

    report = build_report(manifest, exact, near, input_root, args.near_threshold)
    (args.output / "audit_report.md").write_text(report, encoding="utf-8")
    metadata = {
        "input_root": str(input_root),
        "source_archive": (
            str(args.source_archive.resolve()) if args.source_archive else None
        ),
        "source_archive_sha256": (
            sha256_file(args.source_archive) if args.source_archive else None
        ),
        "source_doi": "10.17632/cp65skff89.1",
        "source_url": "https://data.mendeley.com/datasets/cp65skff89/1",
        "license": "CC BY 4.0",
        "valid_image_count": sum(row["status"] == "valid" for row in manifest),
        "total_file_count": len(manifest),
        "near_threshold": args.near_threshold,
    }
    (args.output / "source_metadata.json").write_text(
        json.dumps(metadata, indent=2) + "\n", encoding="utf-8"
    )
    print(
        f"Audited {len(manifest)} files: "
        f"{metadata['valid_image_count']} valid, {len(exact)} exact-duplicate file rows, "
        f"{len(near)} near-duplicate candidates."
    )
    print(f"Audit artifacts: {args.output.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
