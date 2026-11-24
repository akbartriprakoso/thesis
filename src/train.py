#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import platform
from collections import OrderedDict
from pathlib import Path
from typing import Any

from config import (
    load_experiment,
    load_yaml,
    resolve_project_path,
    sha256_file,
)
from data_pipeline import build_datasets, class_weights, prepare_records
from models import build_model, compile_model


def set_determinism(tf, seed: int) -> None:
    tf.keras.utils.set_random_seed(seed)
    try:
        tf.config.experimental.enable_op_determinism()
    except AttributeError:
        pass


def choose_base_checkpoint(project_root: Path, run_id: str) -> Path:
    run_dir = project_root / "runs" / run_id
    checkpoint = run_dir / "best.keras"
    if not checkpoint.is_file():
        raise FileNotFoundError(
            f"Fine-tuning requires the paired feature-extraction checkpoint: {checkpoint}"
        )
    return checkpoint


def serialize_metadata(
    config: dict[str, Any],
    data_config: dict[str, Any],
    manifest_path: Path,
    rows: list[dict[str, str]],
    checkpoint_source: Path | None,
    tf,
) -> dict[str, Any]:
    return OrderedDict(
        experiment_id=config["experiment_id"],
        status="running",
        seed=config["seed"],
        strategy=config["strategy"],
        backbone=config["backbone"],
        weighted_loss=config["weighted_loss"],
        base_experiment=config.get("base_experiment"),
        base_checkpoint=str(checkpoint_source) if checkpoint_source else None,
        learning_rate=(
            config["feature_extraction_learning_rate"]
            if config["strategy"] == "feature_extraction"
            else config["fine_tuning_learning_rate"]
        ),
        input_size=config["backbone_config"]["input_size"],
        batch_size=config["batch_size"],
        max_epochs=config["max_epochs"],
        early_stopping_patience=config["early_stopping_patience"],
        monitor=config["monitor"],
        manifest_path=str(manifest_path),
        manifest_sha256=sha256_file(manifest_path),
        dataset_counts={
            split: sum(row["split"] == split for row in rows)
            for split in ("train", "validation", "test")
        },
        data_config=data_config,
        experiment_config={
            key: value for key, value in config.items() if key != "project_root"
        },
        tensorflow_version=tf.__version__,
        python_version=platform.python_version(),
        platform=platform.platform(),
        devices=[
            {"name": device.name, "type": device.device_type}
            for device in tf.config.list_physical_devices()
        ],
    )


def train_experiment(
    project_root: Path,
    data_config_path: Path,
    experiments_config_path: Path,
    experiment_id: str,
    run_prefix: str,
    max_epochs: int | None = None,
    steps_per_epoch: int | None = None,
    validation_steps: int | None = None,
) -> Path:
    try:
        import tensorflow as tf
    except ImportError as exc:
        raise RuntimeError(
            "TensorFlow is unavailable. Use Python 3.13 or earlier; training cannot "
            "run under the current Python 3.14 interpreter."
        ) from exc

    config = load_experiment(project_root, experiments_config_path, experiment_id)
    data_config = load_yaml(data_config_path)
    data_config["batch_size"] = config["batch_size"]
    data_config["shuffle_seed"] = config["seed"]
    if max_epochs is not None:
        config["max_epochs"] = max_epochs
    rows, manifest_path = prepare_records(project_root, data_config)
    dataset_root = resolve_project_path(project_root, data_config["dataset_root"])
    run_id = f"{run_prefix}{experiment_id}"
    run_dir = project_root / "runs" / run_id

    base_checkpoint = None
    if config["strategy"] == "fine_tuning":
        base_id = config.get("base_experiment")
        if not base_id:
            raise ValueError("Fine-tuning requires base_experiment")
        base_checkpoint = choose_base_checkpoint(project_root, f"{run_prefix}{base_id}")
    run_dir.mkdir(parents=True, exist_ok=False)

    set_determinism(tf, config["seed"])
    datasets = build_datasets(
        rows=rows,
        dataset_root=dataset_root,
        labels=list(config["class_order"]),
        input_size=int(config["backbone_config"]["input_size"]),
        batch_size=int(config["batch_size"]),
        seed=int(config["seed"]),
        family=str(config["backbone_config"]["family"]),
        cache=bool(data_config.get("cache", False)),
        augmentation_config=config.get("augmentation"),
    )
    weights = class_weights(rows, list(config["class_order"])) if config["weighted_loss"] else None

    metadata = serialize_metadata(
        config, data_config, manifest_path, rows, base_checkpoint, tf
    )
    (run_dir / "run.json").write_text(
        json.dumps(metadata, indent=2) + "\n", encoding="utf-8"
    )
    config_out = {
        "experiment": config,
        "data": data_config,
    }
    (run_dir / "resolved_config.json").write_text(
        json.dumps(config_out, indent=2) + "\n", encoding="utf-8"
    )

    trainable_backbone = config["strategy"] == "fine_tuning"
    model = build_model(config, trainable_backbone)
    if base_checkpoint:
        model.load_weights(base_checkpoint)
    learning_rate = (
        config["fine_tuning_learning_rate"]
        if trainable_backbone
        else config["feature_extraction_learning_rate"]
    )
    compile_model(model, learning_rate)

    callbacks = [
        tf.keras.callbacks.EarlyStopping(
            monitor=config["monitor"],
            mode=config["monitor_mode"],
            patience=config["early_stopping_patience"],
            restore_best_weights=True,
        ),
        tf.keras.callbacks.ModelCheckpoint(
            filepath=run_dir / "best.keras",
            monitor=config["monitor"],
            mode=config["monitor_mode"],
            save_best_only=True,
        ),
        tf.keras.callbacks.CSVLogger(run_dir / "history.csv"),
        tf.keras.callbacks.TerminateOnNaN(),
    ]
    history = model.fit(
        datasets["train"],
        validation_data=datasets["validation"],
        epochs=config["max_epochs"],
        steps_per_epoch=steps_per_epoch,
        validation_steps=validation_steps,
        callbacks=callbacks,
        class_weight=weights,
        shuffle=False,
    )
    model.save(run_dir / "final.keras")

    history_payload = history.history
    (run_dir / "history.json").write_text(
        json.dumps(history_payload, indent=2) + "\n", encoding="utf-8"
    )
    best_index = max(
        range(len(history_payload["val_macro_f1"])),
        key=lambda index: (
            history_payload["val_macro_f1"][index],
            history_payload["val_recall_diseased"][index],
        ),
    )
    selection = {
        "experiment_id": experiment_id,
        "selection_split": "validation",
        "best_epoch": best_index + 1,
        "val_macro_f1": history_payload["val_macro_f1"][best_index],
        "val_recall_diseased": history_payload["val_recall_diseased"][best_index],
        "checkpoint": str(run_dir / "best.keras"),
        "test_evaluated": False,
    }
    (run_dir / "selection.json").write_text(
        json.dumps(selection, indent=2) + "\n", encoding="utf-8"
    )
    metadata["status"] = "completed"
    (run_dir / "run.json").write_text(
        json.dumps(metadata, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(selection, indent=2))
    return run_dir


def main() -> int:
    parser = argparse.ArgumentParser(description="Train one thesis experiment.")
    parser.add_argument("--experiment", required=True)
    parser.add_argument("--project-root", type=Path, default=Path.cwd())
    parser.add_argument(
        "--data-config", type=Path, default=Path("configs/data.yaml")
    )
    parser.add_argument(
        "--experiments-config",
        type=Path,
        default=Path("configs/experiments.yaml"),
    )
    parser.add_argument("--run-prefix", default="")
    parser.add_argument(
        "--max-epochs",
        type=int,
        help="Override max epochs for a bounded smoke run.",
    )
    parser.add_argument(
        "--steps-per-epoch",
        type=int,
        help="Limit training batches per epoch; intended only for smoke validation.",
    )
    parser.add_argument(
        "--validation-steps",
        type=int,
        help="Limit validation batches; intended only for smoke validation.",
    )
    args = parser.parse_args()
    project_root = args.project_root.resolve()
    data_config_path = (
        args.data_config
        if args.data_config.is_absolute()
        else project_root / args.data_config
    )
    experiments_config_path = (
        args.experiments_config
        if args.experiments_config.is_absolute()
        else project_root / args.experiments_config
    )
    train_experiment(
        project_root,
        data_config_path,
        experiments_config_path,
        args.experiment,
        args.run_prefix,
        args.max_epochs,
        args.steps_per_epoch,
        args.validation_steps,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
