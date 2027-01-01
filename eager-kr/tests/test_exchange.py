import unittest
from importlib.util import find_spec

from eager_kr import EvidenceGraph, Report


@unittest.skipUnless(
    find_spec("networkx") and find_spec("rdflib"), "install exchange extra"
)
class ExchangeTests(unittest.TestCase):
    def test_round_trip(self):
        from eager_kr.exchange import decode, formats

        t = Report("h", "e", "src", "R17", "V1", "fixed", "M1", "violate")
        g = EvidenceGraph([t, t, t._replace(attempt="R16")])
        for fmt in formats:
            self.assertEqual(g, decode(g.encode(fmt), fmt))

    def test_remote_context(self):
        from eager_kr.exchange import decode

        with self.assertRaises(ValueError):
            decode(b'[{"@context":"https://example.org/"}]', "json-ld")

    def test_unsupported_format(self):
        with self.assertRaises(ValueError):
            EvidenceGraph().encode("html")
