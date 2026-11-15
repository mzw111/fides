"""Check budget behavior and model-only decisions on small constructed inputs."""
import sys
from pathlib import Path
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research"))
from birdnet_budget_compare import POLICIES, select_model


class ModelPolicyTests(unittest.TestCase):
    def setUp(self):
        self.names = ["a.ogg", "b.ogg", "c.ogg"]
        self.costs = np.array([5, 3, 2], dtype=np.int64)
        self.confidence = np.array([0.9, 0.6, 0.4])
        self.novelty = np.array([0.0, 0.5, 1.0])
        self.profiles = np.array([[0.9, 0], [0.6, 0], [0, 0.4]])

    def test_zero_and_full_caps_for_every_policy(self):
        for policy in POLICIES:
            self.assertEqual(select_model(self.names, self.costs, 0, policy,
                                          self.confidence, self.novelty, self.profiles), [])
            self.assertEqual(set(select_model(self.names, self.costs, 10, policy,
                                              self.confidence, self.novelty, self.profiles)), {0, 1, 2})

    def test_predicted_coverage_accounts_for_existing_label(self):
        chosen = select_model(self.names, self.costs, 5, "predicted_species_coverage_per_byte",
                              self.confidence, self.novelty, self.profiles)
        self.assertEqual(set(chosen), {1, 2})

    def test_never_exceeds_byte_cap(self):
        for policy in POLICIES:
            for cap in range(11):
                chosen = select_model(self.names, self.costs, cap, policy,
                                      self.confidence, self.novelty, self.profiles)
                self.assertLessEqual(sum(self.costs[i] for i in chosen), cap)
                self.assertEqual(len(chosen), len(set(chosen)))


if __name__ == "__main__":
    unittest.main()
