"""Run the sample in isolation without credentials, packages or expected answers."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from html import escape
from pathlib import Path

from brief import INPUT, ROOT, build_brief
from report import render


class DemoTests(unittest.TestCase):
    def setUp(self):
        self.inbox = json.loads(INPUT.read_text(encoding="utf-8"))

    def test_sample_outcomes(self):
        items = build_brief(self.inbox)["items"]
        deadline, invite, review = items
        self.assertEqual((deadline["section"], deadline["when"]), ("Primary", "15:00 today"))
        self.assertIn("confirm the final print count", deadline["summary"].lower())
        self.assertEqual((invite["section"], invite["when"]), ("Primary", "10:30–11:00 UTC+03:00"))
        by_id = {m["id"]: m for m in self.inbox["messages"]}
        self.assertIn(invite["when"], by_id[invite["id"]]["body"])
        self.assertEqual((review["section"], review["kind"], review["when"]),
                         ("Review", "forwarding", None))

    def test_fixture_order_and_ids_do_not_determine_outcome(self):
        original = build_brief(self.inbox)["items"]
        self.inbox["messages"].reverse()
        for i, message in enumerate(self.inbox["messages"]):
            message["id"] = f"test-{i}"
        changed = build_brief(self.inbox)["items"]
        for old, new in zip(original, changed):
            self.assertEqual(dict(old, id=new["id"]), new)

    def test_untrusted_text_stays_text(self):
        marker = '<script>alert("fixture")</script>'
        self.inbox["messages"][0].update(sender=marker, subject=marker, body=marker)
        page = render(self.inbox, build_brief(self.inbox))
        self.assertNotIn(marker, page)
        self.assertGreaterEqual(page.count(escape(marker)), 3)
        self.assertIn("default-src 'none'", page)

    def test_missing_fields_are_rejected(self):
        del self.inbox["messages"][0]["body"]
        with self.assertRaises(ValueError):
            build_brief(self.inbox)

    def test_offline_run(self):
        # Fail the run on any attempt to open a socket or start another program.
        runner = """
import runpy, sys
def offline(event, args):
    if event.startswith(('socket.', 'subprocess.', 'os.exec', 'os.spawn', 'os.system')):
        raise RuntimeError('Unexpected operation: ' + event)
sys.addaudithook(offline)
sys.path.insert(0, 'demo')
runpy.run_path('demo/brief.py', run_name='__main__')
"""
        with tempfile.TemporaryDirectory() as temp:
            demo = Path(temp) / "demo"
            (demo / "examples").mkdir(parents=True)
            for name in ("brief.py", "report.py", "report.css", "sunrise.svg", "examples/inbox.json"):
                shutil.copyfile(ROOT / name, demo / name)
            env = {k: os.environ[k] for k in ("SYSTEMROOT", "WINDIR", "TEMP", "TMP") if k in os.environ}
            result = subprocess.run(
                [sys.executable, "-I", "-S", "-B", "-c", runner], cwd=temp, env=env,
                capture_output=True, encoding="utf-8", timeout=15,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("10:30–11:00 UTC+03:00", result.stdout)
            output = demo / "build"
            self.assertEqual({f.name for f in output.iterdir()}, {"brief.json", "brief.html"})
            self.assertEqual((output / "brief.json").read_bytes(),
                             (ROOT / "examples" / "brief.json").read_bytes())
            self.assertEqual((demo / "examples" / "inbox.json").read_bytes(), INPUT.read_bytes())
            page = (output / "brief.html").read_text(encoding="utf-8")
            self.assertEqual(page.count("<details>"), 3)
            self.assertIn("No action taken", page)
            self.assertNotRegex(page.lower(), r"<(?:a|script|form|iframe|img|link)\b|mailto:")


if __name__ == "__main__":
    unittest.main()
