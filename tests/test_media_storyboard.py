import unittest

from media_storyboard import sample_timestamps, storyboard_plan


class StoryboardTests(unittest.TestCase):
    def test_samples_interior_timestamps(self):
        self.assertEqual(sample_timestamps(12, 3), [3.0, 6.0, 9.0])

    def test_builds_ffmpeg_commands_for_video_assets(self):
        result = storyboard_plan([
            {"file": "clips/a.mp4", "filename": "a.mp4", "duration_seconds": 10, "video": {"width": 1920}},
            {"file": "voice.wav", "duration_seconds": 4, "audio": {"codec": "pcm_s16le"}},
        ], count=2, output_dir="thumbs")
        self.assertEqual(result["summary"], {"assets": 1, "frames": 2})
        frame = result["assets"][0]["frames"][0]
        self.assertEqual(frame["timestamp_seconds"], 3.333)
        self.assertEqual(frame["command"][-1], "thumbs/a-01.jpg")

    def test_rejects_invalid_count(self):
        with self.assertRaises(ValueError):
            sample_timestamps(10, 0)


if __name__ == "__main__":
    unittest.main()
