import unittest

from media_gate import quality_gate, validate_record


class MediaGateTests(unittest.TestCase):
    def setUp(self):
        self.good = {
            "file": "good.mp4",
            "duration_seconds": 12.5,
            "video": {"width": 1920, "height": 1080},
            "audio": {"codec": "aac"},
        }

    def test_passes_when_all_rules_are_met(self):
        result = validate_record(self.good, min_duration=10, min_width=1280, min_height=720, require_audio=True)
        self.assertEqual(result, {"file": "good.mp4", "status": "pass", "reasons": []})

    def test_reports_multiple_fail_reasons(self):
        result = validate_record(
            {"file": "bad.mp4", "duration_seconds": 2, "video": {"width": 640, "height": 360}, "audio": {}},
            min_duration=10, min_width=1280, min_height=720, require_audio=True,
        )
        self.assertEqual(result["status"], "fail")
        self.assertEqual(result["reasons"], ["duration_below_minimum", "width_below_minimum", "height_below_minimum", "missing_audio"])

    def test_quality_gate_summary_and_inventory_error(self):
        result = quality_gate([self.good, {"file": "broken.mov", "error": "ffprobe failed"}])
        self.assertEqual(result["summary"], {"total": 2, "pass": 1, "fail": 1})
        self.assertEqual(result["assets"][1]["reasons"], ["inventory_error", "missing_duration"])


if __name__ == "__main__":
    unittest.main()
