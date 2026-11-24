from __future__ import annotations

import sys
import unittest
from pathlib import Path

import numpy as np


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from config import load_experiment, load_manifest, load_yaml, validate_manifest
from data_pipeline import class_weights
from evaluate import metrics_from_confusion


class PipelineContractTests(unittest.TestCase):
    def test_manifest_labels_splits_and_groups_are_valid(self) -> None:
        data_config = load_yaml(PROJECT_ROOT / "configs/data.yaml")
        rows = load_manifest(PROJECT_ROOT / "data/manifest_final.csv")
        validate_manifest(rows, data_config["labels"])
        self.assertEqual(len(rows), 1583)
        self.assertEqual(
            sum(row["label"] == "healthy" for row in rows),
            684,
        )
        self.assertEqual(
            sum(row["label"] == "diseased" for row in rows),
            899,
        )

    def test_experiment_matrix_has_twelve_configs_and_valid_ft_pairs(self) -> None:
        config_path = PROJECT_ROOT / "configs/experiments.yaml"
        raw = load_yaml(config_path)
        self.assertEqual(len(raw["experiments"]), 12)
        for experiment_id, definition in raw["experiments"].items():
            experiment = load_experiment(PROJECT_ROOT, config_path, experiment_id)
            self.assertEqual(experiment["backbone"], definition["backbone"])
            if definition["strategy"] == "fine_tuning":
                self.assertIn(experiment["base_experiment"], raw["experiments"])
                base = raw["experiments"][experiment["base_experiment"]]
                self.assertEqual(base["backbone"], definition["backbone"])
                self.assertEqual(base["weighted_loss"], definition["weighted_loss"])
                self.assertEqual(base["strategy"], "feature_extraction")

    def test_class_weights_use_train_only_counts(self) -> None:
        rows = load_manifest(PROJECT_ROOT / "data/manifest_final.csv")
        weights = class_weights(rows, ["healthy", "diseased"])
        expected_healthy = 1119 / (2 * 478)
        expected_diseased = 1119 / (2 * 641)
        self.assertAlmostEqual(weights[0], expected_healthy)
        self.assertAlmostEqual(weights[1], expected_diseased)

    def test_metrics_from_confusion_are_correct(self) -> None:
        metrics = metrics_from_confusion(np.asarray([[80, 20], [10, 90]]))
        self.assertAlmostEqual(metrics["accuracy"], 0.85)
        self.assertAlmostEqual(metrics["macro_f1"], 0.849624060150376, places=6)
        self.assertAlmostEqual(metrics["weighted_f1"], 0.849624060150376, places=6)
        self.assertAlmostEqual(metrics["per_class"][1]["recall"], 0.9)


if __name__ == "__main__":
    unittest.main()
