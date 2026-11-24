#!/usr/bin/env python3
from __future__ import annotations

from typing import Any


def import_tensorflow():
    try:
        import tensorflow as tf

        return tf
    except ImportError as exc:
        raise RuntimeError(
            "TensorFlow is required. Install this project with Python 3.13 or earlier."
        ) from exc


def build_model(
    config: dict[str, Any], trainable_backbone: bool, weights: str | None = "imagenet"
):
    tf = import_tensorflow()
    input_size = int(config["backbone_config"]["input_size"])
    kwargs = {
        "include_top": False,
        "weights": weights,
        "input_shape": (input_size, input_size, 3),
    }
    backbone_factories = {
        "EfficientNetB0": tf.keras.applications.EfficientNetB0,
        "EfficientNetB2": tf.keras.applications.EfficientNetB2,
        "MobileNetV2": tf.keras.applications.MobileNetV2,
    }
    if config["backbone"] not in backbone_factories:
        raise ValueError(f"Unsupported backbone {config['backbone']!r}")
    backbone = backbone_factories[config["backbone"]](**kwargs)
    backbone.trainable = trainable_backbone
    if not trainable_backbone:
        for layer in backbone.layers:
            layer.trainable = False
    else:
        unfreeze_from = config["backbone_config"]["unfreeze_from_layer"]
        try:
            unfreeze_index = next(
                index
                for index, layer in enumerate(backbone.layers)
                if layer.name == unfreeze_from
            )
        except StopIteration as exc:
            raise ValueError(
                f"Unfreeze layer {unfreeze_from!r} not found in {config['backbone']}"
            ) from exc
        for layer in backbone.layers[:unfreeze_index]:
            layer.trainable = False
        for layer in backbone.layers[unfreeze_index:]:
            layer.trainable = not isinstance(layer, tf.keras.layers.BatchNormalization)

    inputs = tf.keras.Input(shape=(input_size, input_size, 3))
    x = backbone(inputs, training=False if not trainable_backbone else None)
    x = tf.keras.layers.GlobalAveragePooling2D()(x)
    x = tf.keras.layers.Dropout(config["dropout_rate"], seed=config["seed"])(x)
    outputs = tf.keras.layers.Dense(2, activation="softmax", name="predictions")(x)
    model = tf.keras.Model(inputs, outputs, name=config["experiment_id"])
    return model


def compile_model(model, learning_rate: float):
    tf = import_tensorflow()
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=learning_rate),
        loss=tf.keras.losses.CategoricalCrossentropy(),
        metrics=[
            tf.keras.metrics.CategoricalAccuracy(name="accuracy"),
            tf.keras.metrics.Precision(name="precision"),
            tf.keras.metrics.Recall(
                class_id=1, name="recall_diseased"
            ),
            tf.keras.metrics.F1Score(name="macro_f1", average="macro"),
        ],
    )
    return model
