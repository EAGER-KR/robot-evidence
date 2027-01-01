"""Immutable, local evidence and authorization records."""

from dataclasses import dataclass

from .graph import Binding, Scope


@dataclass(frozen=True)
class ReviewContext:
    """Snapshot of the inputs relevant to this request, taken at review time.

    A missing binding means no unique evidence label was available. The two
    membership fields are then None (untested), distinct from a failed check.
    """
    scope: Scope
    proposer: str
    query: str
    min_acquisitions: int
    issuer_models: frozenset[tuple[str, str]]
    binding: Binding | None
    prescribed: bool | None
    tool_matches: bool | None
    proposer_allowed: bool
    grant_present: bool | None
    current: bool
    controller: bool | None
    policy_version: str = "eager-kr/0.1.1"


@dataclass(frozen=True)
class Decision:
    status: str
    label: str | None
    operation: str | None
    supporting_evidence: tuple[str, ...]
    accepted_reports: tuple[str, ...]
    rejected_reports: tuple[tuple[str, str], ...]
    reasons: tuple[str, ...]
    context: ReviewContext | None = None

    @property
    def admitted(self):
        return self.status in ("review", "clear", "veto")

    @property
    def cleared(self):
        return self.status == "clear"

    @property
    def explanation(self):
        return ", ".join(self.reasons) or self.status
