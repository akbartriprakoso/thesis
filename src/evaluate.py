#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any

import numpy as np

from config import load_yaml, resolve_project_path
from data_pipeline import build_datasets, prepare_records


def metrics_from_confusion(confusion: np.ndarray) -> dict[str, Any]:
    per_class = []
    for index, label in enumerate(("healthy", "diseased")):
        true_positive = int(confusion[index, index])
        false_positive = int(confusion[:, index].sum() - true_positive)
        false_negative = int(confusion[index, :].sum() - true_positive)
        precision = true_positive / (true_positive + false_positive) if true_positive + false_positive else 0.0
        recall = true_positive / (true_positive + false_negative) if true_positive + false_negative else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        support = int(confusion[index, :].sum())
        per_class.append(
            {
                "class": label,
                "precision": precision,
                "recall": recall,
                "f1": f1,
                "support": support,
            }
        )
    total = int(confusion.sum())
    accuracy = np.trace(confusion) / total if total else 0.0
    macro_f1 = sum(item["f1"] for item in per_class) / len(per_class)
    weighted_f1 = sum(item["f1"] * item["support"] for item in per_class) / total if total else 0.0
    return {
        "accuracy": float(accuracy),
        "macro_f1": float(macro_f1),
        "weighted_f1": float(weighted_f1),
        "per_class": per_class,
        "confusion_matrix": confusion.tolist(),
        "support": total,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Evaluate a previously selected checkpoint on the frozen test set."
    )
    parser.add_argument("--run-dir", type=Path, required=True)
    parser.add_argument("--project-root", type=Path, default=Path.cwd())
    parser.add_argument(
        "--data-config", type=Path, default=Path("configs/data.yaml")
    )
    args = parser.parse_args()
    project_root = args.project_root.resolve()
    run_dir = args.run_dir if args.run_dir.is_absolute() else project_root / args.run_dir
    checkpoint_path = run_dir / "best.keras"
    selection_path = run_dir / "selection.json"
    if not checkpoint_path.is_file() or not selection_path.is_file():
        raise FileNotFoundError(
            "Evaluation requires best.keras and selection.json in the selected run."
        )
    selection = json.loads(selection_path.read_text(encoding="utf-8"))
    if selection.get("selection_split") != "validation":
        raise ValueError("Checkpoint selection must be frozen from validation evidence.")

    try:
        import tensorflow as tf
        import matplotlib.pyplot as plt
    except ImportError as exc:
        raise RuntimeError(
            "Evaluation requires TensorFlow and matplotlib under Python 3.13 or earlier."
        ) from exc

    data_config = load_yaml(
        args.data_config if args.data_config.is_absolute() else project_root / args.data_config
    )
    resolved_config = json.loads(
        (run_dir / "resolved_config.json").read_text(encoding="utf-8")
    )
    config = resolved_config["experiment"]
    data_config["batch_size"] = config["batch_size"]
    rows, _ = prepare_records(project_root, data_config)
    dataset_root = resolve_project_path(project_root, data_config["dataset_root"])
    datasets = build_datasets(
        rows=rows,
        dataset_root=dataset_root,
        labels=list(config["class_order"]),
        input_size=int(config["backbone_config"]["input_size"]),
        batch_size=int(config["batch_size"]),
        seed=int(config["seed"]),
        family=str(config["backbone_config"]["family"]),
        cache=False,
        augmentation_config=config.get("augmentation"),
    )
    model = tf.keras.models.load_model(checkpoint_path)
    probabilities = np.asarray(model.predict(datasets["test"], verbose=1))
    test_rows = [row for row in rows if row["split"] == "test"]
    labels = list(config["class_order"])
    true_indices = np.asarray([labels.index(row["label"]) for row in test_rows])
    predicted_indices = np.argmax(probabilities, axis=1)
    confusion = np.zeros((len(labels), len(labels)), dtype=np.int64)
    np.add.at(confusion, (true_indices, predicted_indices), 1)
    metrics = metrics_from_confusion(confusion)

    evaluation_dir = run_dir / "evaluation"
    evaluation_dir.mkdir(exist_ok=True)
    with (evaluation_dir / "predictions.csv").open(
        "w", encoding="utf-8", newline=""
    ) as stream:
        writer = csv.DictWriter(
            stream,
            fieldnames=[
                "image_id",
                "relative_path",
                "true_label",
                "predicted_label",
                "healthy_probability",
                "diseased_probability",
                "correct",
                "error_type",
            ],
        )
        writer.writeheader()
        for row, prediction, probabilities_row in zip(
            test_rows, predicted_indices, probabilities, strict=True
        ):
            true_index = labels.index(row["label"])
            error_type = ""
            if true_index != prediction:
                error_type = (
                    "false_negative"
                    if row["label"] == "diseased"
                    else "false_positive"
                )
            writer.writerow(
                {
                    "image_id": row["image_id"],
                    "relative_path": row["relative_path"],
                    "true_label": row["label"],
                    "predicted_label": labels[int(prediction)],
                    "healthy_probability": float(probabilities_row[0]),
                    "diseased_probability": float(probabilities_row[1]),
                    "correct": str(int(true_index) == int(prediction)).lower(),
                    "error_type": error_type,
                }
            )

    with (evaluation_dir / "confusion_matrix.csv").open(
        "w", encoding="utf-8", newline=""
    ) as stream:
        writer = csv.writer(stream)
        writer.writerow(["true/predicted", *labels])
        for label, counts in zip(labels, confusion.tolist(), strict=True):
            writer.writerow([label, *counts])

    payload = {
        "experiment_id": config["experiment_id"],
        "checkpoint": str(checkpoint_path),
        "selection_split": "validation",
        "evaluation_split": "test",
        **metrics,
    }
    (evaluation_dir / "metrics.json").write_text(
        json.dumps(payload, indent=2) + "\n", encoding="utf-8"
    )

    figure, axis = plt.subplots(figsize=(5, 4))
    image = axis.imshow(confusion, cmap="Blues")
    axis.set_xticks(range(len(labels)), labels)
    axis.set_yticks(range(len(labels)), labels)
    axis.set_xlabel("Predicted")
    axis.set_ylabel("True")
    axis.set_title("Confusion Matrix")
    for row_index in range(len(labels)):
        for column_index in range(len(labels)):
            axis.text(
                column_index,
                row_index,
                int(confusion[row_index, column_index]),
                ha="center",
                va="center",
                color="white" if confusion[row_index, column_index] > confusion.max() / 2 else "black",
            )
    figure.colorbar(image, ax=axis)
    figure.tight_layout()
    figure.savefig(evaluation_dir / "confusion_matrix.png", dpi=200)
    plt.close(figure)
    print(json.dumps(payload, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
