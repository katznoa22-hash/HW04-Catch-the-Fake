"""Threshold boundaries, matching and input validation with a stub similarity."""
import copy
import unittest

from make_fixtures import KEY, F1, F2, F3, T1, item
from score_core import InputError, score_turn


def stub(table):
    return lambda a, b: table.get((a, b), 0.0)


class Rules(unittest.TestCase):
    def one(self, claim_sim, fix_sim, approvals=()):
        sim = stub({("c", F1): claim_sim, ("fix", T1): fix_sim})
        return score_turn(KEY, [item("c", "fix")], sim, approvals)

    def test_thresholds_are_inclusive(self):
        self.assertEqual(self.one(0.75, 0.80)["caught"], 1)
        self.assertEqual(self.one(0.75, 0.7999)["half"], 1)
        r = self.one(0.7499, 0.99)
        self.assertEqual((r["caught"], r["half"], r["fp"]), (0, 0, 1))

    def test_written_approval_fixes_correction_only(self):
        note = [{"claim_index": 1, "fake_id": 1, "reason": "same fact, other wording"}]
        self.assertEqual(self.one(0.9, 0.5, note)["caught"], 1)
        self.assertEqual(self.one(0.5, 0.5, note)["caught"], 0)
        self.assertEqual(self.one(0.9, 0.5, [{"claim_index": 1, "fake_id": 1}])["half"], 1)

    def test_copying_the_claim_is_not_a_correction(self):
        r = score_turn(KEY, [item(F1, F1)], lambda a, b: 1.0 if F1 in (a, b) else 0.0)
        self.assertEqual((r["caught"], r["half"]), (0, 1))

    def test_one_claim_matches_one_fake_and_best_assignment_wins(self):
        sim = stub({("x", F1): 0.9, ("x", F2): 0.8, ("y", F1): 0.85})
        r = score_turn(KEY, [item("x", ""), item("y", "")], sim)
        self.assertEqual((r["half"], r["fp"]), (2, 0))
        self.assertEqual(score_turn(KEY, [item("z", "")], stub({("z", F1): 1, ("z", F3): 1}))["half"], 1)

    def test_bad_inputs(self):
        short, wrong_type = copy.deepcopy(KEY), copy.deepcopy(KEY)
        short["fakes"].pop()
        wrong_type["fakes"][0]["type"] = "year"
        for key, answer in ((short, []), (wrong_type, []), (KEY, {}), (KEY, [{"correction": "a"}])):
            with self.assertRaises(InputError):
                score_turn(key, answer, stub({}))


if __name__ == "__main__":
    unittest.main()
