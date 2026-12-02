import hashlib
import tempfile
import unittest
from pathlib import Path

from media_hash import hash_inventory, hash_record


class HashTests(unittest.TestCase):
    def test_hashes_file_incrementally(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            media = root / "clip.mp4"
            media.write_bytes(b"sample media bytes")
            result = hash_record({"file": "clip.mp4"}, base_dir=root)
            self.assertEqual(result["status"], "hashed")
            self.assertEqual(result["sha256"], hashlib.sha256(b"sample media bytes").hexdigest())
            self.assertEqual(result["size_bytes"], 18)

    def test_reports_missing_and_inventory_errors(self):
        result = hash_inventory([
            {"file": "missing.mp4"},
            {"file": "broken.mp4", "error": "ffprobe failed"},
        ])
        self.assertEqual(result["summary"], {"total": 2, "hashed": 0, "missing": 1, "unreadable": 1})


if __name__ == "__main__":
    unittest.main()
