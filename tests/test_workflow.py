import tempfile
import unittest
from pathlib import Path

from workflow.checks import check
from workflow.draft import Claim, Draft, load, save
from workflow.gate import Blocked, approve, publish


def good():
    return Draft("d1", "I tested 20 drafts. The API allows 150 requests a day.", [
        Claim("I tested 20 drafts", "personal", confirmed=True),
        Claim("150 requests a day", "external", source="https://example.com/docs")])


class Checks(unittest.TestCase):
    def test_good_draft_passes(self):
        self.assertEqual(check(good()), [])

    def test_missing_source(self):
        d = good(); d.claims[1].source = ""
        self.assertIn("no source link", check(d)[0])

    def test_unconfirmed_personal_claim(self):
        d = good(); d.claims[0].confirmed = False
        self.assertIn("not confirmed", check(d)[0])

    def test_unlisted_number(self):
        d = good(); d.text += " It saved 5 hours."
        self.assertIn("'5'", check(d)[0])

    def test_punctuation_after_number(self):
        d = Draft("x", "I ran 20, then stopped.", [Claim("I ran 20", "personal", confirmed=True)])
        self.assertEqual(check(d), [])

    def test_generic_phrase_and_length(self):
        self.assertTrue(check(Draft("x", "This is a game changer")))
        self.assertTrue(check(Draft("x", "a" * 3001)))


class Gate(unittest.TestCase):
    def setUp(self):
        self.sent = []

    def assertNotSent(self, d):
        with self.assertRaises(Blocked):
            publish(d, self.sent.append)
        self.assertEqual(self.sent, [])

    def test_unapproved_is_blocked(self):
        self.assertNotSent(good())

    def test_status_alone_is_not_enough(self):
        d = good(); d.status = "approved"
        self.assertNotSent(d)

    def test_one_character_edit_is_blocked(self):
        d = good(); approve(d); d.text += "!"
        self.assertNotSent(d)

    def test_failing_draft_cannot_be_approved(self):
        d = good(); d.claims = []
        with self.assertRaises(Blocked):
            approve(d)

    def test_publishes_exact_text_once(self):
        d = good(); approve(d); publish(d, self.sent.append)
        self.assertEqual(self.sent, [good().text])
        with self.assertRaises(Blocked):
            publish(d, self.sent.append)

    def test_failed_send_stays_approved(self):
        d = good(); approve(d)
        def fail(_): raise OSError("network")
        with self.assertRaises(OSError):
            publish(d, fail)
        self.assertEqual(d.status, "approved")

    def test_save_and_load(self):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / "d.json"; d = good(); approve(d); save(d, p)
            self.assertEqual(load(p), d)


if __name__ == "__main__":
    unittest.main()
