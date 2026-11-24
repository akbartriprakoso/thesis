#!/usr/bin/env python3
from __future__ import annotations

import csv
import hashlib
from pathlib import Path
from typing import Any

import yaml


def load_yaml(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as stream:
        value = yaml.safe_load(stream)
    if not isinstance(value, dict):
        raise ValueError(f"Expected a mapping in {path}")
    return value


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def resolve_project_path(project_root: Path, value: str) -> Path:
    path = Path(value)
    return path if path.is_absolute() else project_root / path


def load_experiment(
    project_root: Path, config_path: Path, experiment_id: str
) -> dict[str, Any]:
    raw = load_yaml(config_path)
    experiments = raw.get("experiments")
    defaults = raw.get("defaults")
    backbones = raw.get("backbones")
    if not isinstance(experiments, dict) or experiment_id not in experiments:
        raise ValueError(
            f"Unknown experiment {experiment_id!r}; available: "
            f"{sorted(experiments or {})}"
        )
    if not isinstance(defaults, dict) or not isinstance(backbones, dict):
        raise ValueError("Configuration requires defaults and backbones mappings")

    experiment = experiments[experiment_id]
    if not isinstance(experiment, dict):
        raise ValueError(f"Experiment {experiment_id} must be a mapping")
    merged = {**defaults, **experiment}
    backbone_name = merged["backbone"]
    if backbone_name not in backbones:
        raise ValueError(f"Unknown backbone {backbone_name!r}")
    merged["experiment_id"] = experiment_id
    merged["backbone_config"] = backbones[backbone_name]
    merged["project_root"] = str(project_root)
    merged["config_path"] = str(config_path)
    return merged


def load_manifest(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if not rows:
        raise ValueError(f"Manifest is empty: {path}")
    required = {"relative_path", "label", "split", "source_group_id", "sha256"}
    missing = required - set(rows[0])
    if missing:
        raise ValueError(f"Manifest is missing columns: {sorted(missing)}")
    return rows


def validate_manifest(rows: list[dict[str, str]], labels: list[str]) -> None:
    observed_labels = {row["label"] for row in rows}
    if observed_labels != set(labels):
        raise ValueError(
            f"Manifest labels {sorted(observed_labels)} do not match config {labels}"
        )
    observed_splits = {row["split"] for row in rows}
    if observed_splits != {"train", "validation", "test"}:
        raise ValueError(f"Manifest splits must include train, validation, test: {observed_splits}")

    group_splits: dict[str, set[str]] = {}
    for row in rows:
        group_splits.setdefault(row["source_group_id"], set()).add(row["split"])
    leaked = {
        group: sorted(splits)
        for group, splits in group_splits.items()
        if len(splits) != 1
    }
    if leaked:
        raise ValueError(f"Group leakage detected in manifest: {leaked}")
