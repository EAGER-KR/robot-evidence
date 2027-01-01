"""Run each Python snippet in an independent namespace."""

import re
import unittest
from importlib.util import find_spec
from pathlib import Path


class GuideTests(unittest.TestCase):
    def test_guides(self):
        base = Path(__file__).resolve().parents[1]
        snippets = 0
        for p in [base / "README.md", *sorted((base / "docs").glob("*.md"))]:
            for code in re.findall(r"```python\n(.*?)```", p.read_text(), re.DOTALL):
                if "eager_kr.exchange" in code and not (
                    find_spec("networkx") and find_spec("rdflib")
                ):
                    continue
                with self.subTest(guide=p.name):
                    exec(compile(code, str(p), "exec"), {})  # noqa: S102 - checked-in examples are trusted test code
                snippets += 1
        self.assertGreaterEqual(snippets, 2)

    @unittest.skipUnless(
        find_spec("networkx") and find_spec("rdflib"), "install exchange extra"
    )
    def test_jsonld_path(self):
        from tempfile import TemporaryDirectory

        from eager_kr import EvidenceGraph, Report

        g = EvidenceGraph([Report("h", "e", "s", "r", "v", "fixed", "m", "support")])
        with TemporaryDirectory() as tmp:
            p = Path(tmp) / "inspection.jsonld"
            p.write_bytes(g.encode("jsonld"))
            self.assertEqual(g, EvidenceGraph.load(p))
