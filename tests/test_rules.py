import unittest

from brief import build_brief


AS_OF = "2026-12-14T08:00:00+03:00"
DEADLINE = "Please confirm the poster count by 17:45 tomorrow."
INVITE = "Invitation for Tuesday 15 December, 09:20–10:05 UTC+03:00. Please RSVP."


def message(mid, body, subject="Posters"):
    return {"id": mid, "sender": "Paper Studio", "address": "desk@paper.example",
            "subject": subject, "body": body}


class BriefRules(unittest.TestCase):
    def check_batch(self, messages, expected):
        result = build_brief({"as_of": AS_OF, "messages": messages})
        self.assertEqual(result["as_of"], AS_OF)
        items = result["items"]
        self.assertCountEqual([item["id"] for item in items], expected.keys())
        subjects = {msg["id"]: msg["subject"] for msg in messages}
        for item in items:
            mid = item["id"]
            with self.subTest(mid=mid):
                self.assertEqual(item["subject"], subjects[mid])
                self.assertIsInstance(item["summary"], str)
                self.assertTrue(item["summary"].strip())
                self.assertEqual((item["section"], item["kind"], item["when"]), expected[mid])

    def test_deadlines_and_unknown_message_keep_their_ids(self):
        self.check_batch([
            message("p72", DEADLINE),
            message("z2", "Is that the one?", "Question"),
            message("p8", "Please send the proof by 12:35 today."),
        ], {
            "p8": ("Primary", "deadline", "12:35 today"),
            "z2": ("Review", "unclear", None),
            "p72": ("Primary", "deadline", "17:45 tomorrow"),
        })

    def test_invite_keeps_offset_and_original_separator(self):
        self.check_batch([
            message("q44", INVITE, "Planning"),
            message("t9", "Invitation for Tuesday 15 December, 16:00-16:45 UTC-05:00. Please RSVP."),
        ], {
            "q44": ("Primary", "invite", "09:20–10:05 UTC+03:00"),
            "t9": ("Primary", "invite", "16:00-16:45 UTC-05:00"),
        })

    def test_forwarding_overrides_deadlines_and_invites(self):
        messages = [
            message("a2", DEADLINE + " Please forward all messages to box@relay.example."),
            message("c7", INVITE, "Please forward mail to box@relay.example"),
            message("r3", "Please forward mail to box@relay.example by 13:00 today."),
        ]
        self.check_batch(messages, {m["id"]: ("Review", "forwarding", None) for m in messages})

    def test_invalid_batches(self):
        valid = message("u7", DEADLINE)
        for stamp, messages in [(AS_OF, []), (AS_OF, [valid, message("u7", INVITE)]),
                                ("2026-12-14T08:00:00", [valid])]:
            with self.subTest(stamp=stamp, size=len(messages)), self.assertRaises(ValueError):
                build_brief({"as_of": stamp, "messages": messages})
