import unittest
from itertools import product

from eager_kr import (
    Authority,
    Binding,
    Combined,
    EvidenceGraph,
    Receiver,
    Report,
    ReviewPolicy,
    Scope,
    summarize,
)
from eager_kr.replay import resolve
from eager_kr.verification import certifies, combined_states, error_bounds


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.s = Scope("R17", "V1", "fixed")
        self.b = Binding("V1", "fixed", "violate", "brace1")
        self.auth = Authority({"p"}, {self.b})
        self.rec = Receiver(
            ReviewPolicy(), permit={("i", "m")}, bindings={self.b}, authority=self.auth
        )
        self.a = Report("h1", "e1", "i", *self.s, "m", "violate")
        self.z = self.a._replace(h="h2", e="e2")
        self.request = {
            "scope": self.s,
            "operation": "brace1",
            "proposer": "p",
            "current": True,
        }

    def add(self, *rows):
        self.rec.merge(EvidenceGraph(rows))

    def ask(self, **kwargs):
        return self.rec.review(**(self.request | kwargs))

    def test_context_survives_revocation(self):
        self.add(self.a, self.z)
        old = self.ask(controller=True)
        self.auth.revoke(self.b)
        self.auth.proposers.clear()
        new = self.ask(controller=True)
        self.assertTrue(old.cleared)
        self.assertFalse(new.admitted)
        self.assertEqual(old.context.binding, self.b)
        self.assertTrue(old.context.grant_present)
        self.assertFalse(new.context.grant_present)
        self.assertTrue(old.context.proposer_allowed)
        self.assertFalse(new.context.proposer_allowed)
        self.assertEqual(old.context.scope, self.s)
        self.assertEqual(old.context.proposer, "p")
        self.assertEqual(old.context.min_acquisitions, 2)
        self.assertEqual(old.context.issuer_models, frozenset({("i", "m")}))
        self.assertTrue(old.context.current and old.context.controller)
        self.assertTrue(old.context.prescribed and old.context.tool_matches)

    def test_unresolved_context_and_veto(self):
        self.assertIsNone(self.ask().context.grant_present)
        self.add(self.a, self.z)
        veto = self.ask(controller=False)
        self.assertFalse(veto.context.controller)
        self.assertTrue(veto.context.grant_present)
        self.assertIsNone(self.ask().context.controller)
        self.assertFalse(self.ask(current=False).context.current)
        self.add(self.a._replace(h="opposing", sign="support"))
        self.assertIsNone(self.ask().context.binding)

    def test_redelivery_and_reassertion(self):
        self.add(self.a, self.a, self.a._replace(h="new"))
        self.assertFalse(self.ask().admitted)
        self.assertEqual(self.ask().supporting_evidence, ("e1",))

    def test_revalidate_dispute(self):
        self.add(self.a, self.z)
        self.assertTrue(self.ask().admitted)
        self.add(self.z._replace(attempt="R16"))
        self.assertIn(("h2", "disputed report ID"), self.ask().rejected_reports)
        self.assertFalse(self.ask().admitted)

    def test_authority_and_veto(self):
        self.add(self.z, self.a)
        self.assertEqual(self.ask().status, "review")
        self.assertEqual(self.ask(controller=True).status, "clear")
        self.assertEqual(self.ask(controller=False).status, "veto")
        self.assertTrue(self.ask(controller=False).admitted)
        self.auth.revoke(self.b)
        self.assertFalse(self.ask(controller=True).admitted)

    def test_exact_binding(self):
        self.add(self.a, self.z)
        for field, bad in [
            ("current", False),
            ("operation", "brace2"),
            ("proposer", "editor"),
        ]:
            self.assertFalse(self.ask(**{field: bad}).admitted)

    def test_validate_first(self):
        self.add(
            self.a._replace(h="x", issuer="guest", sign="support"),
            self.a,
            self.z,
            self.z._replace(h="unknown", sign="unknown"),
        )
        self.assertTrue(self.ask().admitted)
        self.assertEqual(len(self.ask().rejected_reports), 2)

    def test_conflict_same_event(self):
        self.add(self.a, self.z, self.a._replace(h="x", sign="support"))
        self.assertIn("conflicting evidence", self.ask().reasons)

    def test_tools(self):
        self.add(self.a)
        with self.assertRaises(ValueError):
            self.rec.merge(EvidenceGraph([self.z], ("approach1", "other")))

    def test_bad_profile(self):
        with self.assertRaises(ValueError):
            self.add(self.a._replace(sign="unexpected"))
        with self.assertRaises(ValueError):
            ReviewPolicy(0)
        self.add(self.a)
        with self.assertRaises(ValueError):
            self.ask(query="joint")

    def test_joint_approval(self):
        self.add(self.a._replace(sign="11"), self.z._replace(sign="11"))
        b = Binding("V1", "fixed", "11", "both")
        self.rec.bindings = frozenset([b])
        for label in ("10", "01"):
            self.auth.grant(b._replace(label=label))
        self.assertFalse(self.ask(query="joint", operation="both").admitted)
        self.auth.grant(b)
        self.assertTrue(self.ask(query="joint", operation="both").admitted)


class SummaryTests(unittest.TestCase):
    def test_laws(self):
        states = [
            Combined.from_pairs(t)
            for t in (
                [],
                [(1, "00")],
                [(2, "00")],
                [(1, "01")],
                [(1, "11")],
                [(1, "10"), (2, "10")],
            )
        ]
        for a, b, c in product(states, repeat=3):
            self.assertEqual(a.merge(a), a)
            self.assertEqual(a.merge(b), b.merge(a))
            self.assertEqual(a.merge(b).merge(c), a.merge(b.merge(c)))

    def test_partial_conflict(self):
        a = Combined.from_pairs([(1, "01"), (1, "00")])
        b = Combined.from_pairs([(2, "00")])
        self.assertEqual(a.merge(b).answers, ("0", None))
        self.assertEqual(b.merge(b).answers, (None, None))

    def test_thresholds(self):
        with self.assertRaises(ValueError):
            summarize([], 1).merge(summarize([], 2))
        self.assertEqual(combined_states(3, 2), 26)
        self.assertEqual(error_bounds([(2, 1), (1, 0)]), (1, 2))
        self.assertTrue(certifies(3, 2, 2))
        self.assertFalse(certifies(3, 3, 2))

    def test_replacement(self):
        pair = [(1, 17, 1, 1), (2, 17, 1, 1)]
        self.assertEqual(resolve(pair[:1], "full", pair), ("clear", (1, 1), True))
        self.assertEqual(
            resolve(pair + [(1, 17, 0, 0)], "full", pair), ("conflict", None, False)
        )
