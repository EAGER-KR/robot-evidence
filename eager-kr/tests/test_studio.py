"""End-to-end contract, course, and cross-runtime regression tests."""
import contextlib
from itertools import product
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from xml.etree import ElementTree

from eager_kr import Authorization, Inspection, ObservationGraph, Procedure, Rule, Scenario

BASE = Path(__file__).resolve().parents[1]


@contextlib.contextmanager
def scratch():
    original = Path.cwd()
    with tempfile.TemporaryDirectory() as folder:
        try:
            os.chdir(folder)
            yield
        finally:
            os.chdir(original)


class Studio(unittest.TestCase):
    def setUp(self):
        self.p = Procedure("lot", "v1", "intact", "release", "reinspect", "m",
                           Rule("score", "ratio", "<=", .05))
        self.job = Scenario(self.p, sources=["camera"], proposer="lead")
        self.job.measure("r1", "A", "camera", .03, "ratio")
        self.job.measure("r2", "A", "camera", .03, "ratio")
        self.job.measure("r3", "B", "camera", .02, "ratio")

    def test_seal_regression(self):
        self.job.grant("reinspect")
        r = self.job.review("reinspect", current=True)
        self.assertEqual((r.candidate, r.permission), ("release", "inapplicable"))
        self.assertNotIn("missing", r.explain())
        self.assertIn("existing permission", r.explain())
        self.assertIn("previous report", r.explain_reports()[1])
        self.assertIn("describes", r.svg())
        self.assertEqual(r.steps, ("counted", "same acquisition", "counted"))
        self.assertEqual(self.job.review("release", current=True).permission, "missing")
        self.job.grant("release")
        self.job.observe("r4", "C", "camera", "violate")
        d = self.job.review("release", current=True, controller=True)
        self.assertEqual((d.status, d.support, d.violate), ("hold", ("A","B"), ("C",)))
        self.assertEqual((d.permission, d.controller), ("unchecked", "not reached"))

    def test_snapshot(self):
        self.job.grant(self.job.authorization("release"))
        with scratch():
            d = self.job.review("release", current=True, controller=False)
            d.save("case.json")
            d.graph.export("graph.json")
            self.job.revoke("release")
            self.assertEqual(Inspection.replay("case.json"), d)
            data = d.to_dict()
            data["trace"]["status"] = "clear"
            with self.assertRaises(ValueError):
                Inspection.from_dict(data)
            with self.assertRaises(ValueError):
                ObservationGraph.load("case.json")
            g = ObservationGraph.load("graph.json")
            self.assertEqual(set(g.to_dict()), {"format","procedure","rows"})
            self.assertIn(("delivery/3", "cites", "acquisition/B"), g.edges())
            self.assertIn("report/r1", g.nodes())
            for obj in (g,d):
                ElementTree.fromstring(obj.svg())
            other = Scenario(self.p, sources=["camera"], proposer="lead")
            other.receive(g)
            self.assertEqual(other.review("release", current=True).permission, "missing")

    def test_inputs(self):
        for value in (False, float("nan"), float("inf"), "1", 2**53):
            with self.assertRaises(ValueError):
                self.job.measure("x","A","camera",value,"ratio")
        with self.assertRaises(ValueError):
            self.job.measure("x","A","camera",2,"percent")
        with self.assertRaises(ValueError):
            self.job.observe("x y","A","camera","unknown")
        with self.assertRaises(ValueError):
            self.job.grant(Authorization("lead","v2","intact","support","release"))
        with self.assertRaises(ValueError):
            self.job.receive(ObservationGraph(Procedure("other","v1","ok","a","b","m")))
        g = self.job.graph.to_dict()
        g["rows"][0]["value"] = .9
        with self.assertRaises(ValueError):
            ObservationGraph.from_dict(g)
        self.assertEqual(len(self.job.graph.rows),3)

    def test_dispute_before_projection(self):
        self.job.measure("r3","B","camera",.04,"ratio")
        self.assertEqual(self.job.review("release",current=True).support, ("A",))
        self.assertEqual(self.job.history("release",current=True)[-1].steps[-1], "disputed report ID")

    def test_course(self):
        book = json.loads((BASE/"docs/course.ipynb").read_text(encoding="utf8"))
        count = 0
        with scratch():
            for cell in book["cells"]:
                code = "".join(cell["source"])
                if code.startswith("## "):
                    namespace = {}
                    count += 1
                if cell["cell_type"] != "code" or "IPython.display" in code:
                    continue
                with contextlib.redirect_stdout(io.StringIO()) as stream:
                    exec(code, namespace)
                self.assertEqual(stream.getvalue(), "".join(cell["outputs"][0]["text"]))
        self.assertEqual(count,10)

    @unittest.skipUnless(shutil.which("node") and (BASE.parent/"review.js").exists(),
                         "Cross-runtime check requires repository checkout and Node")
    def test_browser_contract(self):
        cases = []
        for signs in product(("support","violate","unknown"), repeat=2):
            for granted, current, controller, operation in product(
                    (False,True), (False,True), (None,False,True), self.p.tools):
                j = Scenario(self.p, sources=["camera"], proposer="lead")
                if granted:
                    j.grant(operation)
                j.observe("r","A","camera",signs[0])
                j.observe("r","A","camera",signs[0])
                j.observe("s","A","camera",signs[0])
                j.observe("t","B","camera",signs[1])
                j.observe("u","C","guest","support")
                j.observe("z","C","camera","support")
                j.observe("z","D","camera","support")
                for d in j.history(operation,current=current,controller=controller):
                    cases.append(d.to_dict())
        cases.append(self.job.review("release",current=True).to_dict())
        js = """
        const engine = require('./review.js'), assert = require('node:assert/strict');
        const cases = JSON.parse(require('node:fs').readFileSync(0,'utf8'));
        for(const {trace,...inputs} of cases) assert.deepEqual(engine.evaluate(inputs),trace);
        process.stdout.write(engine.python(cases.at(-1)));
        """
        program = subprocess.run(["node","-e",js],cwd=BASE.parent,input=json.dumps(cases),
                                 capture_output=True,text=True)
        self.assertEqual(program.returncode,0,program.stderr[:1500])
        with scratch(), contextlib.redirect_stdout(io.StringIO()):
            exec(program.stdout,{})
            self.assertEqual(Inspection.replay("private.json").to_dict(),cases[-1])
