#!/usr/bin/env python3
from __future__ import annotations

from collections import Counter
from pathlib import Path
from typing import Any

from config import load_manifest, resolve_project_path, validate_manifest


def prepare_records(
    project_root: Path, data_config: dict[str, Any]
) -> tuple[list[dict[str, str]], Path]:
    manifest_path = resolve_project_path(project_root, data_config["manifest"])
    dataset_root = resolve_project_path(project_root, data_config["dataset_root"])
    if not manifest_path.is_file():
        raise FileNotFoundError(f"Manifest not found: {manifest_path}")
    if not dataset_root.is_dir():
        raise FileNotFoundError(f"Dataset root not found: {dataset_root}")
    rows = load_manifest(manifest_path)
    validate_manifest(rows, list(data_config["labels"]))
    missing = [
        row["relative_path"]
        for row in rows
        if not (dataset_root / row["relative_path"]).is_file()
    ]
    if missing:
        raise FileNotFoundError(
            f"{len(missing)} manifest paths are missing; first missing: {missing[:3]}"
        )
    return rows, manifest_path


def class_weights(
    rows: list[dict[str, str]], labels: list[str]
) -> dict[int, float]:
    counts = Counter(row["label"] for row in rows if row["split"] == "train")
    total = sum(counts.values())
    return {
        index: total / (len(labels) * counts[label])
        for index, label in enumerate(labels)
    }


def build_datasets(
    rows: list[dict[str, str]],
    dataset_root: Path,
    labels: list[str],
    input_size: int,
    batch_size: int,
    seed: int,
    family: str,
    cache: bool,
    augmentation_config: dict[str, Any] | None = None,
) -> dict[str, Any]:
    try:
        import tensorflow as tf
    except ImportError as exc:
        raise RuntimeError(
            "TensorFlow is required for training. Use Python 3.13 or earlier and "
            "install requirements.txt."
        ) from exc

    label_to_index = {label: index for index, label in enumerate(labels)}
    augmentation_config = augmentation_config or {}
    augmentation = tf.keras.Sequential(
        [
            tf.keras.layers.RandomFlip("horizontal", seed=seed),
            tf.keras.layers.RandomRotation(
                augmentation_config.get("rotation_factor", 1 / 24), seed=seed
            ),
            tf.keras.layers.RandomZoom(
                (
                    augmentation_config.get("zoom_height_factor", 0.1),
                    augmentation_config.get("zoom_width_factor", 0.1),
                ),
                seed=seed,
            ),
            tf.keras.layers.RandomBrightness(
                augmentation_config.get("brightness_factor", 0.15),
                value_range=(0.0, 255.0),
                seed=seed,
            ),
        ],
        name="train_augmentation",
    )

    def decode(path: tf.Tensor) -> tf.Tensor:
        image = tf.io.read_file(path)
        image = tf.io.decode_jpeg(image, channels=3)
        image = tf.image.resize(image, [input_size, input_size], method="bicubic")
        return tf.cast(image, tf.float32)

    def preprocess(image: tf.Tensor) -> tf.Tensor:
        if family == "mobilenet":
            return tf.keras.applications.mobilenet_v2.preprocess_input(image)
        return image

    datasets: dict[str, Any] = {}
    for split in ("train", "validation", "test"):
        split_rows = [row for row in rows if row["split"] == split]
        paths = [str(dataset_root / row["relative_path"]) for row in split_rows]
        targets = [label_to_index[row["label"]] for row in split_rows]
        dataset = tf.data.Dataset.from_tensor_slices(
            (paths, tf.constant(targets, dtype=tf.int32))
        )
        if split == "train":
            dataset = dataset.shuffle(
                buffer_size=len(split_rows), seed=seed, reshuffle_each_iteration=True
            )
        dataset = dataset.map(
            lambda path, target: (decode(path), tf.one_hot(target, len(labels))),
            num_parallel_calls=tf.data.AUTOTUNE,
            deterministic=True,
        )
        if split == "train":
            dataset = dataset.map(
                lambda image, target: (preprocess(augmentation(image, training=True)), target),
                num_parallel_calls=tf.data.AUTOTUNE,
                deterministic=False,
            )
        else:
            dataset = dataset.map(
                lambda image, target: (preprocess(image), target),
                num_parallel_calls=tf.data.AUTOTUNE,
                deterministic=True,
            )
        if cache:
            dataset = dataset.cache()
        dataset = dataset.batch(batch_size).prefetch(tf.data.AUTOTUNE)
        datasets[split] = dataset
    return datasets
