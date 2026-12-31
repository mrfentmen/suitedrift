import json, unittest
from tools.pilot_summary import summarize


class PilotSummary(unittest.TestCase):
    def test_empty(self):
        self.assertIsNone(summarize([])["median_seconds_correct"])

    def test_only_correct_attempts_are_timed(self):
        rows = ["RESULT " + json.dumps(dict(correct=ok, seconds=t, commands=2, reuse=True))
                for ok, t in [(True, 30), (False, 4), (True, 50)]]
        self.assertEqual(summarize(rows), dict(completed=3, correct=2, would_reuse=3,
                                               median_seconds_correct=40, median_commands=2))

    def test_reject_extra_data_without_echo(self):
        with self.assertRaisesRegex(ValueError, "^Invalid RESULT on line 1$"):
            summarize(['RESULT {"name":"sensitive"}'])
