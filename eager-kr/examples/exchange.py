"""Three formats, two replicas and a disputed ID."""

from itertools import permutations

from eager_kr import EvidenceGraph, Report, Scope
from eager_kr.exchange import decode, formats
from eager_kr.merge import merge_validated

scope = Scope("R17", "V1", "fixed")
first = Report("h1", "cam:1", "inspector", *scope, "M1", "10")
second = first._replace(h="h2", e="cam:2")
local = EvidenceGraph([first])
for source, target in permutations(formats, 2):
    for dispute in (False, True):
        peer = EvidenceGraph(
            [second, first._replace(attempt="R16") if dispute else first]
        )
        mid = decode(peer.encode(source), source)
        incoming = decode(mid.encode(target), target)
        assert incoming == peer
        answers = merge_validated(
            local.reports, incoming.reports, scope, {("inspector", "M1")}
        ).answers
        assert answers == ((None, None) if dispute else ("1", "10"))
        print(source, target, "disputed" if dispute else "intact", answers)
