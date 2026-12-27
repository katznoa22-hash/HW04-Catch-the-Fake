"""End-to-end scoring on SYNTHETIC fixtures with the real embedding model."""
import contextlib
import io
import unittest
from functools import lru_cache

import judge_tools
import score_turn as cli
from make_fixtures import CASES, OUT
from score_core import load_json, score_turn

SIM = lru_cache(maxsize=None)(judge_tools.cosine_sim)
KEY = str(OUT / "SYNTHETIC_key.json")


def answer_path(case):
    return str(OUT / f"SYNTHETIC_answer_{case}.json")


def run_cli(*args):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = cli.main(list(args))
    return code, out.getvalue(), err.getvalue()


class Fixtures(unittest.TestCase):
    def test_expected_scores(self):
        for case, (_, expected) in CASES.items():
            with self.subTest(case=case):
                r = score_turn(load_json(KEY), load_json(answer_path(case)), SIM)
                actual = tuple(r[k] for k in ("caught", "half", "missed", "fp", "score"))
                print(f"\n  {case:<18} expected {expected}  actual {actual}", end="")
                self.assertEqual(actual, expected)

    def test_duplicates_are_listed(self):
        r = score_turn(load_json(KEY), load_json(answer_path("duplicates")), SIM)
        self.assertEqual(r["duplicates_ignored"], [2, 3])

    def test_reproducible(self):
        first = run_cli(KEY, answer_path("partial"))
        self.assertEqual(first, run_cli(KEY, answer_path("partial")))
        self.assertIn('"scoreboard_row": "2,agent-a,agent-b,3,1,1,1,0,5.0,"', first[1])

    def test_invalid_json(self):
        code, out, err = run_cli(KEY, answer_path("invalid"))
        self.assertEqual((code, out), (2, ""))
        self.assertIn("invalid JSON", err)


if __name__ == "__main__":
    unittest.main()
