"""Review a request against current evidence and receiver-local facts."""

from dataclasses import dataclass

from .audit import Decision, ReviewContext
from .authority import Authority
from .evidence import validate
from .graph import Binding, EvidenceGraph, Scope
from .merge import summarize


@dataclass(frozen=True)
class ReviewPolicy:
    min_acquisitions: int = 2

    def __post_init__(self):
        if type(self.min_acquisitions) is not int or self.min_acquisitions < 1:
            raise ValueError("Require a positive integer threshold")


def gates(eligible, bound, authorized, current, controller):
    admitted = bool(eligible and bound and authorized and current is True)
    return admitted, admitted and controller is True


def review(sets, branch, k, tools, request, approval, proposer, current, controller):
    """Scalar policy adapter for one already validated scope."""
    if branch not in (0, 1) or type(k) is not int or k < 1:
        raise ValueError("Invalid branch or threshold")
    return gates(
        len(sets[branch]) >= k and not sets[1 - branch],
        tools[branch] == request,
        proposer and (branch, request) in approval,
        current,
        controller,
    )


class Receiver:
    def __init__(self, policy: ReviewPolicy, *, permit, bindings, authority: Authority):
        self.policy = policy
        self.permit = frozenset(permit)
        self.bindings = frozenset(bindings)
        self.authority = authority
        self.graph = None

    def merge(self, graph: EvidenceGraph):
        self.graph = graph if self.graph is None else self.graph.merge(graph)

    def review(
        self,
        scope: Scope,
        *,
        proposer,
        operation,
        current,
        query="scalar",
        controller=None,
    ):
        if query not in ("scalar", "alignment", "joint"):
            raise ValueError("Unknown query")
        if not isinstance(scope, Scope) or not all(type(x) is str and x for x in scope):
            raise ValueError("A complete Scope is required")
        if not all(type(x) is str and x for x in (proposer, operation)):
            raise ValueError("Named proposer and operation required")
        if type(current) is not bool or (controller is not None and type(controller) is not bool):
            raise ValueError("Use booleans for current and controller, or None for no controller result")
        g = self.graph or EvidenceGraph()
        good, bad = validate(g.reports, scope, self.permit)
        scalar = ("support", "violate")
        if any((r.sign in scalar) != (query == "scalar") for r in good):
            raise ValueError("Wrong report profile for query")
        state = summarize(
            ((r.e, r.sign[:1] if query == "alignment" else r.sign) for r in good),
            self.policy.min_acquisitions,
        )
        label = state.label
        issues = []
        if state.conflict:
            issues.append("conflicting evidence")
        elif state.answer is None:
            issues.append("insufficient distinct acquisitions")
        binding = prescribed = tool_matches = granted = None
        proposer_allowed = proposer in self.authority.proposers
        if label is not None:
            binding = Binding(scope.version, scope.assumption, label, operation)
            prescribed = binding in self.bindings
            granted = binding in self.authority.approvals
            if not prescribed:
                issues.append("unbound operation")
            if query == "scalar":
                tool_matches = g.tools[scalar.index(label)] == operation
            if tool_matches is False:
                issues.append("tool mismatch")
            if not self.authority.allows(proposer, binding):
                issues.append("missing local authority")
        if current is not True:
            issues.append("readings not current")
        status = "hold" if issues else "review"
        if not issues and controller is not None:
            status = "clear" if controller is True else "veto"
            if status == "veto":
                issues.append("controller veto")
        return Decision(
            status,
            label,
            operation,
            tuple(sorted({r.e for r in good})) if label else (),
            tuple(r.h for r in good),
            bad,
            tuple(issues),
            ReviewContext(
                scope=scope, proposer=proposer, query=query,
                min_acquisitions=self.policy.min_acquisitions,
                issuer_models=frozenset((i, m) for i, m in self.permit),
                binding=binding, prescribed=prescribed, tool_matches=tool_matches,
                proposer_allowed=proposer_allowed, grant_present=granted,
                current=current, controller=controller,
            ),
        )
