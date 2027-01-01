import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from runpy import run_path

from eager_kr import Eager
from eager_kr.replay import decide


class FirstReview(unittest.TestCase):
    def setUp(self):
        self.job = Eager(attempt="17", version="a", assumption="surface intact",
                         operation="pack", recovery="inspect", reporter="camera",
                         model="v2", proposer="planner")

    def report(self, name, sample, verdict="violate"):
        self.job.observe(report_id=name, observation_id=sample, verdict=verdict)

    def test_beginner_walkthrough(self):
        out = StringIO()
        with redirect_stdout(out):
            run_path(str(Path(__file__).resolve().parents[1] / "examples/start.py"))
        self.assertEqual(out.getvalue().splitlines(), [
            "hold 1 insufficient distinct acquisitions",
            "hold 1 insufficient distinct acquisitions", "review 2 review"])

    def test_inspection(self):
        self.report("1", "a")
        self.report("2", "b")
        check = self.job.evaluate
        self.assertEqual(check("inspect", current=True).status, "hold")
        self.job.authorize("inspect")
        self.assertEqual(check("inspect", current=False).status, "hold")
        self.assertEqual(check("inspect", current=True).status, "review")
        self.assertEqual(check("inspect", current=True, controller=False).status, "veto")
        prior = check("inspect", current=True, controller=True)
        self.assertTrue(prior.cleared)
        self.job.revoke("inspect")
        self.assertFalse(check("inspect", current=True, controller=True).admitted)
        self.assertTrue(prior.context.grant_present)
        self.assertIn("unbound operation", check("pack", current=True).reasons)

    def test_conflict_and_dispute(self):
        self.job.authorize("pack")
        self.report("h1", "a", "support")
        self.report("h2", "b", "support")
        self.report("h3", "c", "unknown")
        self.assertTrue(self.job.evaluate("pack", current=True).admitted)
        self.report("h4", "a")
        self.assertIn("conflicting evidence", self.job.evaluate("pack", current=True).reasons)
        self.report("h4", "b")
        d = self.job.evaluate("pack", current=True)
        self.assertIn(("h4", "disputed report ID"), d.rejected_reports)
        self.assertTrue(d.admitted)

    def test_configuration_errors(self):
        with self.assertRaises(ValueError):
            self.job.authorize("brace1")
        with self.assertRaises(ValueError):
            self.report("", "a")
        with self.assertRaises(ValueError):
            self.report("1", "a", "11")
        with self.assertRaises(ValueError):
            self.job.evaluate("inspect", current="yes")

    def test_substitution_precedes_local_checks(self):
        changes = 0
        for (a, b), count in [((0, 0), 30), ((1, 0), 60), ((0, 1), 30), ((1, 1), 60)]:
            rows = [(i, 17, a, b) for i in (1, 2)]
            original = decide(rows)[1]
            self.assertEqual(original, (a, b))
            self.assertEqual(decide(rows, "always_both"), ("clear", (1, 1)))
            changes += count * (original != (1, 1))
            self.assertEqual(decide(rows, "always_both", approved=())[0], "authority")
            self.assertEqual(decide(rows, "always_both", controller=False)[0], "veto")
        self.assertEqual(changes, 120)
