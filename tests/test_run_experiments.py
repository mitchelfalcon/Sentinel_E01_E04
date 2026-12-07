import tempfile
import unittest
from pathlib import Path

from scripts.run_experiments import execute, sha256


class TestExperimentRunner(unittest.TestCase):
    def test_e04_is_isolated_and_reproducible(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            first = execute("E04", base / "run-one", seed=42, count=100, n=200)
            second = execute("E04", base / "run-two", seed=42, count=100, n=200)
            self.assertEqual(first["summary"], second["summary"])
            self.assertEqual(first["summary"]["delivered"], 97)
            self.assertEqual(first["summary"]["p95_ms"], 67.484)

    def test_sha256_is_available(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sample.txt"
            path.write_text("SENTINEL", encoding="utf-8")
            self.assertEqual(len(sha256(path)), 64)


if __name__ == "__main__":
    unittest.main()
