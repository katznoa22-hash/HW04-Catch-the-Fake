# /// script
# requires-python = ">=3.10"
# dependencies = ["matplotlib==3.10.7"]
# ///
"""Tests for analysis/: uv run tests/test_analysis.py

The metric tests use SYNTHETIC turns (the official game has no FP, half or missed to exercise them).
The reproducibility tests use the official repository files and only write to temporary folders.
"""
import hashlib
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "analysis"))
from analyze import counts, pr_cells, winner

SYNTHETIC = [
    {"detector": "agent-a", "caught": 2, "half": 1, "missed": 2, "fp": 1, "score": 4.0},
    {"detector": "agent-b", "caught": 2, "half": 0, "missed": 3, "fp": 0, "score": 4.0},
]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inputs():
    files = [ROOT / "scoreboard.csv", *ROOT.glob("agent-?/keys/*"), *ROOT.glob("agent-?/turns/*")]
    return {str(f.relative_to(ROOT)): digest(f) for f in files}


class SyntheticMetrics(unittest.TestCase):
    def test_half_counts_as_detection(self):
        self.assertEqual(counts(SYNTHETIC[:1]), (3, 1, 2))
        self.assertEqual(pr_cells(SYNTHETIC[:1]), [3, 1, 2, "0.750", "0.600"])

    def test_no_claims_gives_no_precision(self):
        empty = [{"caught": 0, "half": 0, "missed": 1, "fp": 0}]
        self.assertEqual(pr_cells(empty)[3:], ["n/a", "0.000"])

    def test_tie_is_broken_by_false_accusations(self):
        self.assertTrue(winner(SYNTHETIC)[2].startswith("agent-b"))


class OfficialReproducibility(unittest.TestCase):
    def test_two_runs_match_each_other_and_the_committed_files(self):
        before = inputs()
        with tempfile.TemporaryDirectory() as one, tempfile.TemporaryDirectory() as two:
            for folder in (one, two):
                subprocess.run([sys.executable, str(ROOT / "analysis" / "analyze.py"), "--out", folder],
                               check=True, capture_output=True)
            for name in ("debate.png", "analysis/results.md"):
                self.assertEqual(digest(Path(one, name)), digest(Path(two, name)), name)
                fresh, committed = Path(one, name).read_bytes(), (ROOT / name).read_bytes()
                if name.endswith(".md"):  # git may check text files out with CRLF
                    committed = committed.replace(b"\r\n", b"\n")
                self.assertTrue(fresh == committed, f"stale: {name}")
        self.assertEqual(before, inputs(), "the analysis changed an input file")

    def test_report_tables_match_generated_tables(self):
        report = (ROOT / "debate.md").read_text(encoding="utf-8")
        generated = (ROOT / "analysis" / "results.md").read_text(encoding="utf-8")
        rows = [line for line in generated.splitlines() if line.startswith("|")]
        self.assertEqual([line for line in rows if line not in report.splitlines()], [])

    def test_python_files_are_within_150_lines(self):
        for path in [*ROOT.glob("analysis/*.py"), Path(__file__)]:
            self.assertLessEqual(len(path.read_text(encoding="utf-8").splitlines()), 150, path.name)


if __name__ == "__main__":
    unittest.main()
