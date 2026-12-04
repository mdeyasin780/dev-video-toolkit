import hashlib
import tempfile
import unittest
from pathlib import Path

from media_verify import verify_manifest


class VerifyTests(unittest.TestCase):
    def test_detects_match_mismatch_and_missing(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "good.mp4").write_bytes(b"good")
            (root / "changed.mp4").write_bytes(b"changed")
            manifest = {"algorithm": "sha256", "assets": [
                {"file": "good.mp4", "sha256": hashlib.sha256(b"good").hexdigest()},
                {"file": "changed.mp4", "sha256": hashlib.sha256(b"old").hexdigest()},
                {"file": "missing.mp4", "sha256": "0" * 64},
            ]}
            result = verify_manifest(manifest, base_dir=root)
            self.assertEqual(result["summary"], {"total": 3, "match": 1, "mismatch": 1, "missing": 1, "unreadable": 0, "invalid_manifest": 0})
            self.assertEqual(result["assets"][1]["status"], "mismatch")
            self.assertNotEqual(result["assets"][1]["expected_sha256"], result["assets"][1]["actual_sha256"])

    def test_flags_invalid_manifest_record(self):
        result = verify_manifest({"assets": [{"file": "clip.mp4"}]})
        self.assertEqual(result["summary"]["invalid_manifest"], 1)


if __name__ == "__main__":
    unittest.main()
