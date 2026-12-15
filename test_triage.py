import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from triage import analyze

HERE = Path(__file__).parent

class TriageTests(unittest.TestCase):
    def test_summary(self):
        r = analyze(HERE / "sample_log.csv")
        self.assertEqual((r["valid_rows"], r["successes"], r["failures"]), (6, 2, 4))
        self.assertEqual(r["invalid_rows"], [8])
        self.assertEqual(r["review_flags"], [{"account": "demo-ami", "failures": 3}])

    def test_higher_threshold(self):
        self.assertEqual(analyze(HERE / "sample_log.csv", 4)["review_flags"], [])

    def test_bad_header(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.csv"
            path.write_text("account,outcome\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Expected CSV"):
                analyze(path)

    def test_json_cli(self):
        result = subprocess.run([sys.executable, str(HERE / "triage.py"),
                                 str(HERE / "sample_log.csv"), "--json"],
                                text=True, capture_output=True, check=True)
        self.assertEqual(json.loads(result.stdout)["failures"], 4)

if __name__ == "__main__":
    unittest.main()
