import unittest
from pathlib import Path

from media_timeline import timeline_from_inventory


class TimelineTests(unittest.TestCase):
    def test_exports_readable_assets_as_sequential_otio_clips(self):
        result = timeline_from_inventory([
            {"file": "clips/a.mp4", "filename": "a.mp4", "duration_seconds": 2.5},
            {"file": "clips/b.mov", "filename": "b.mov", "duration_seconds": 1.0},
            {"file": "clips/broken.mp4", "error": "ffprobe failed"},
        ], name="Rushes", rate=25)
        self.assertEqual(result["OTIO_SCHEMA"], "Timeline.1")
        track = result["tracks"]["children"][0]
        self.assertEqual(track["kind"], "Video")
        self.assertEqual([clip["name"] for clip in track["children"]], ["a.mp4", "b.mov"])
        first = track["children"][0]
        self.assertTrue(first["media_reference"]["target_url"].startswith("file://"))
        self.assertEqual(first["source_range"]["duration"]["value"], 62.5)
        self.assertEqual(first["source_range"]["duration"]["rate"], 25)

    def test_rejects_non_positive_rate(self):
        with self.assertRaises(ValueError):
            timeline_from_inventory([], rate=0)


if __name__ == "__main__":
    unittest.main()
