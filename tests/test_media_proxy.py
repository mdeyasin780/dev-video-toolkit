import unittest

from media_proxy import proxy_assessment, proxy_report


class ProxyTests(unittest.TestCase):
    def test_recommends_high_resolution_large_asset(self):
        result = proxy_assessment({
            "file": "clips/4k.mp4",
            "filename": "4k.mp4",
            "size_bytes": 600_000_000,
            "bit_rate": 80_000_000,
            "video": {"width": 3840, "height": 2160},
        })
        self.assertEqual(result["status"], "recommended")
        self.assertEqual(result["reasons"], ["high_resolution", "large_file", "high_bitrate"])

    def test_distinguishes_audio_and_unreadable_records(self):
        audio = proxy_assessment({"file": "voice.wav", "audio": {"codec": "pcm_s16le"}})
        unreadable = proxy_assessment({"file": "broken.mp4", "error": "ffprobe failed"})
        self.assertEqual(audio["status"], "not_applicable")
        self.assertEqual(unreadable["status"], "unreadable")

    def test_report_counts_assessment_statuses(self):
        result = proxy_report([
            {"file": "a.mp4", "video": {"width": 1280, "height": 720}},
            {"file": "b.mp4", "video": {"width": 3840, "height": 2160}},
        ])
        self.assertEqual(result["summary"], {"total": 2, "recommended": 1, "not_needed": 1, "not_applicable": 0, "unreadable": 0})


if __name__ == "__main__":
    unittest.main()
