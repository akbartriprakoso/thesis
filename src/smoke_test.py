#!/usr/bin/env python3
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from config import load_experiment, load_yaml, resolve_project_path
from data_pipeline import build_datasets, prepare_records
from models import build_model, compile_model


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Smoke-test dataset loading, model construction, and one train step."
    )
    parser.add_argument("--experiment", default="M01")
    parser.add_argument("--project-root", type=Path, default=Path.cwd())
    args = parser.parse_args()
    project_root = args.project_root.resolve()

    try:
        import tensorflow as tf
    except ImportError as exc:
        raise RuntimeError(
            "Smoke test requires TensorFlow under Python 3.13 or earlier."
        ) from exc

    config = load_experiment(
        project_root, project_root / "configs/experiments.yaml", args.experiment
    )
    data_config = load_yaml(project_root / "configs/data.yaml")
    data_config["batch_size"] = 2
    rows, _ = prepare_records(project_root, data_config)
    dataset_root = resolve_project_path(project_root, data_config["dataset_root"])
    datasets = build_datasets(
        rows,
        dataset_root,
        labels=list(config["class_order"]),
        input_size=int(config["backbone_config"]["input_size"]),
        batch_size=2,
        seed=int(config["seed"]),
        family=str(config["backbone_config"]["family"]),
        cache=False,
        augmentation_config=config.get("augmentation"),
    )
    trainable_backbone = config["strategy"] == "fine_tuning"
    model = build_model(
        config, trainable_backbone=trainable_backbone, weights=None
    )
    learning_rate = (
        config["fine_tuning_learning_rate"]
        if trainable_backbone
        else config["feature_extraction_learning_rate"]
    )
    compile_model(model, learning_rate=learning_rate)
    train_images, train_labels = next(iter(datasets["train"]))
    result = model.train_on_batch(
        train_images,
        train_labels,
        return_dict=True,
    )
    validation_images, validation_labels = next(iter(datasets["validation"]))
    predictions = model.predict(validation_images, verbose=0)
    assert predictions.shape == (validation_labels.shape[0], 2), predictions.shape
    assert abs(float(predictions.sum(axis=1).mean()) - 1.0) < 1e-5
    print(
        {
            "python": sys.version.split()[0],
            "tensorflow": tf.__version__,
            "experiment": args.experiment,
            "train_batch_shape": list(train_images.shape),
            "prediction_shape": list(predictions.shape),
            "trainable_backbone": trainable_backbone,
            "train_result": result,
        }
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
