"""Check the animation recording against the actual example programs."""
import contextlib
import io
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[2]
EXAMPLES = ROOT / "eager-kr/examples"


def execute(code, scope):
    log = io.StringIO()
    with contextlib.redirect_stdout(log):
        exec(code, scope)
    return log.getvalue()


class GettingStarted(unittest.TestCase):
    @unittest.skipUnless((ROOT / "guide.html").exists(), "Requires the website checkout")
    def test_recorded_program(self):
        html = (ROOT / "guide.html").read_text(encoding="utf8")
        frames = json.loads(re.search(r'id="recording">(.*?)</script>', html, re.S)[1])
        self.assertEqual(len(frames), 5)
        scope = {}
        for frame in frames:
            self.assertEqual(execute(frame["code"],scope).strip(), frame["output"])
            if "status" in frame:
                self.assertEqual(scope["result"].status, frame["status"])
                self.assertEqual(list(scope["result"].violate), frame["ids"])
                self.assertEqual(scope["job"].graph.to_dict()["rows"], frame["rows"])
        full = (EXAMPLES / "first_review.py").read_text(encoding="utf8")
        self.assertEqual(execute(full, {}), "".join(f["output"]+"\n" for f in frames))
        self.assertEqual(scope["result"].controller,"pending")
        changed = {}
        execute(full.replace("value=91", "value=74"), changed)
        self.assertEqual(changed["result"].status,"hold")

    def test_agent_boundary(self):
        program = (EXAMPLES / "agent_review.py").read_text(encoding="utf8")
        self.assertEqual(execute(program, {}).splitlines(), [
            "Agent proposed: inspect", "EAGER returned: review",
            "Controller received: inspect", "Final status: veto"])
        denied = execute(program.replace('job.grant("inspect")', ''), {})
        self.assertNotIn("Controller received", denied)
        self.assertTrue(denied.endswith("Final status: hold\n"))
