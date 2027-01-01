"""A single decision through corroboration, review, clearance and revocation."""

from eager_kr import (
    Authority,
    Binding,
    EvidenceGraph,
    Receiver,
    Report,
    ReviewPolicy,
    Scope,
)

scope = Scope("R17", "V1", "fixed")
brace = Binding("V1", "fixed", "violate", "brace1")
authority = Authority(proposers={"planner"})
authority.grant(brace)
receiver = Receiver(
    ReviewPolicy(2), permit={("inspector", "M1")}, bindings={brace}, authority=authority
)
first = Report("h1", "cam:17", "inspector", *scope, "M1", "violate")
receiver.merge(EvidenceGraph([first, first._replace(h="h2")]))
request = {
    "scope": scope,
    "proposer": "planner",
    "operation": "brace1",
    "current": True,
}


def check(expected, controller=None):
    d = receiver.review(**request, controller=controller)
    print(d.status, d.supporting_evidence, d.explanation)
    assert d.status == expected


check("hold")
receiver.merge(EvidenceGraph([first._replace(h="h3", e="cam:18")]))
check("review")
check("veto", False)
check("clear", True)
authority.revoke(brace)
check("hold", True)
