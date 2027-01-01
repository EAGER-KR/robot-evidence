"""Receiver-local permission to propose and approval of an exact versioned binding."""

from dataclasses import dataclass, field

from .graph import Binding


@dataclass
class Authority:
    proposers: set[str] = field(default_factory=set)
    approvals: set[Binding] = field(default_factory=set)

    def grant(self, binding):
        self.approvals.add(binding)

    def revoke(self, binding):
        self.approvals.discard(binding)

    def allows(self, proposer, binding):
        return proposer in self.proposers and binding in self.approvals
