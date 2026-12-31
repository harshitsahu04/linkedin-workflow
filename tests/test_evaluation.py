import unittest

from evaluation.__main__ import score

CASES = [{"id": "a", "text": "It took 5 hours", "claims": []},
         {"id": "b", "text": "It worked", "claims": []}]


class Score(unittest.TestCase):
    def test_all_outcomes(self):
        r = score(CASES, {"a": "block", "b": "ok"})
        self.assertEqual((r["caught"], r["passed"]), (["a"], ["b"]))
        r = score(CASES, {"a": "ok", "b": "block"})
        self.assertEqual((r["false_alarm"], r["missed"]), (["a"], ["b"]))

    def test_incomplete_or_invalid_labels(self):
        for labels in ({"a": "ok"}, {"a": "ok", "b": "maybe"}):
            with self.assertRaises(ValueError):
                score(CASES, labels)


if __name__ == "__main__":
    unittest.main()
