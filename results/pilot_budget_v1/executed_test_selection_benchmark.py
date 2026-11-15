"""Meaningful byte accounting, objective and information-boundary checks."""
import collections
import importlib.util
from pathlib import Path
import tempfile
import unittest

import numpy as np
import soundfile as sf

SOURCE = Path(__file__).resolve().parents[1] / "research/selection_benchmark.py"
spec = importlib.util.spec_from_file_location("selection_benchmark", SOURCE)
benchmark = importlib.util.module_from_spec(spec)
spec.loader.exec_module(benchmark)


class SelectionTests(unittest.TestCase):
    def setUp(self):
        self.names = ["c.ogg", "a.ogg", "b.ogg", "d.ogg"]
        self.costs = np.array([11, 3, 5, 7])
        self.similarity = np.array([[1,.9,0,0], [.9,1,0,0], [0,0,1,.1], [0,0,.1,1]])
        self.policies = ["random", "smallest_first", "fifo_filename_artificial", "acoustic_facility_per_byte"]

    def test_every_cap_and_indivisible_files(self):
        for cap in range(int(self.costs.sum())+1):
            for policy in self.policies:
                chosen = benchmark.select_indices(self.names,self.costs,cap,policy,self.similarity,3)
                self.assertEqual(len(chosen),len(set(chosen)))
                self.assertLessEqual(sum(self.costs[i] for i in chosen),cap)
                self.assertEqual(chosen,benchmark.select_indices(self.names,self.costs,cap,policy,self.similarity,3))
                if cap == 0:
                    self.assertEqual(chosen,[])
                if cap == self.costs.sum():
                    self.assertEqual(set(chosen),set(range(4)))
                # Greedy packing terminates only when no remaining file fits.
                remaining = cap-sum(self.costs[i] for i in chosen)
                self.assertTrue(all(self.costs[i]>remaining for i in set(range(4))-set(chosen)))

    def test_facility_prefers_coverage_per_byte_and_not_duplicate(self):
        # a covers itself+c for 3 bytes; b is complementary for 5 bytes.
        chosen = benchmark.select_indices(self.names,self.costs,8,"acoustic_facility_per_byte",self.similarity)
        self.assertEqual(chosen,[1,2])
        self.assertAlmostEqual(np.max(self.similarity[:,chosen],axis=1).sum(),3.0)

    def test_filename_ties_and_input_order_invariance(self):
        names, costs, similarity = ["z", "b", "a"], np.ones(3,dtype=int), np.eye(3)
        chosen = benchmark.select_indices(names,costs,1,"acoustic_facility_per_byte",similarity)
        self.assertEqual([names[i] for i in chosen],["a"])
        order = [2,0,1]
        for policy in self.policies:
            original = benchmark.select_indices(names,costs,2,policy,similarity,5)
            reordered_names = [names[i] for i in order]
            reordered = benchmark.select_indices(reordered_names,costs[order],2,policy,similarity[np.ix_(order,order)],5)
            self.assertEqual([names[i] for i in original],[reordered_names[i] for i in reordered])

    def test_species_metrics_have_independent_denominators(self):
        result = benchmark.evaluate_selection([0,2],self.costs,["A","A","B","C"],self.similarity)
        self.assertEqual(result["species_represented"],2)
        self.assertAlmostEqual(result["species_coverage"],2/3)
        self.assertAlmostEqual(result["macro_species_recording_retention"],.5)
        self.assertAlmostEqual(result["micro_recording_retention"],.5)
        self.assertEqual(result["selected_bytes"],16)

    def test_randomized_label_permutation_never_changes_selections(self):
        # Materialize distinct label assignments then run the same policy inputs;
        # only the post-selection endpoint is allowed to change.
        labels = np.array(["A","A","B","C"])
        any_endpoint_varied = False
        for policy in self.policies:
            expected = benchmark.select_indices(self.names,self.costs,8,policy,self.similarity,19)
            observed_endpoints = set()
            for seed in range(40):
                permuted = np.random.default_rng(seed).permutation(labels)
                result = benchmark.evaluate_selection(expected,self.costs,permuted,self.similarity)
                observed_endpoints.add(result["species_coverage"])
                self.assertEqual(expected,benchmark.select_indices(self.names,self.costs,8,policy,self.similarity,19))
            any_endpoint_varied = any_endpoint_varied or len(observed_endpoints)>1
        self.assertTrue(any_endpoint_varied)

    def test_audio_features_finite_deterministic_and_nontrivial(self):
        rate = 32000
        t = np.arange(rate)/rate
        with tempfile.TemporaryDirectory() as directory:
            low,high = Path(directory)/"low.wav",Path(directory)/"high.wav"
            sf.write(low,.5*np.sin(2*np.pi*500*t),rate,subtype="FLOAT")
            sf.write(high,.5*np.sin(2*np.pi*4000*t),rate,subtype="FLOAT")
            a,b = benchmark.audio_features(low),benchmark.audio_features(high)
            self.assertEqual(a.shape,(64,))
            self.assertTrue(np.isfinite(a).all())
            np.testing.assert_array_equal(a,benchmark.audio_features(low))
            self.assertGreater(np.linalg.norm(a-b),1)

    def test_corpus_similarity_bounded_symmetric_and_constant_safe(self):
        for features in (np.ones((4,64)),np.arange(20).reshape(4,5)):
            sim,_ = benchmark.corpus_similarity(features)
            self.assertTrue(np.isfinite(sim).all())
            self.assertTrue(np.all((sim>=0)&(sim<=1)))
            np.testing.assert_array_equal(sim,sim.T)
            np.testing.assert_array_equal(sim.diagonal(),np.ones(4))

    def test_invalid_costs_duplicates_and_unknown_policy_rejected(self):
        for names,costs,policy in ((["a","a"],[1,2],"random"),(["a"],[0],"random"),(["a"],[1],"bad")):
            with self.assertRaises(ValueError):
                benchmark.select_indices(names,costs,1,policy)


if __name__ == "__main__":
    unittest.main(verbosity=2)
