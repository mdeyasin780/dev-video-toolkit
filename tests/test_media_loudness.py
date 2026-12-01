import unittest

from media_loudness import assess_loudness, loudness_report


class LoudnessTests(unittest.TestCase):
    def test_passes_measurement_within_targets(self):
        result = assess_loudness({"file": "mix.wav", "input_i": -16.2, "input_tp": -1.4})
        self.assertEqual(result["status"], "pass")
        self.assertEqual(result["reasons"], [])

    def test_flags_loudness_and_true_peak(self):
        result = assess_loudness({"file": "mix.wav", "measured_I": -12, "measured_TP": -0.2})
        self.assertEqual(result["status"], "review")
        self.assertEqual(result["reasons"], ["integrated_loudness_out_of_range", "true_peak_too_high"])

    def test_reports_missing_measurements(self):
        result = loudness_report([{"file": "unknown.wav"}])
        self.assertEqual(result["summary"], {"total": 1, "pass": 0, "review": 1})
        self.assertIn("missing_integrated_loudness", result["assets"][0]["reasons"])
        self.assertIn("missing_true_peak", result["assets"][0]["reasons"])


if __name__ == "__main__":
    unittest.main()
