"""Single-attempt scalar interface. All inputs are already authenticated by the caller."""

from .authority import Authority
from .graph import Binding, EvidenceGraph, Report, Scope
from .policy import Receiver, ReviewPolicy


def _name(value):
    if type(value) is not str or not value.strip():
        raise ValueError("Provide a nonempty name or identifier")
    return value


class Eager:
    """Review one named procedure in one attempt, with one reporter/model pair.

    Use another instance for the next attempt. For cross-scope disputes, multiple
    reporters or joint decisions, use Receiver with the complete raw history.
    """

    def __init__(self, *, attempt, version, assumption, operation, recovery,
                 reporter, model, proposer, min_observations=2):
        self._scope = Scope(_name(attempt), _name(version), _name(assumption))
        self._tools = (_name(operation), _name(recovery))
        if operation == recovery:
            raise ValueError("Use different names for the planned and recovery operations")
        self._reporter, self._model = _name(reporter), _name(model)
        self._proposer = _name(proposer)
        self._bindings = {
            tool: Binding(version, assumption, verdict, tool)
            for tool, verdict in zip(self._tools, ("support", "violate"))
        }
        self._authority = Authority(proposers={self._proposer})
        self._receiver = Receiver(
            ReviewPolicy(min_acquisitions=min_observations),
            permit={(reporter, model)}, bindings=self._bindings.values(),
            authority=self._authority,
        )
        self._receiver.merge(EvidenceGraph(tools=self._tools))

    def _binding(self, operation):
        if _name(operation) not in self._bindings:
            raise ValueError("Choose a configured operation or recovery")
        return self._bindings[operation]

    @property
    def graph(self):
        """Snapshot of all symbolic reports and both operation names."""
        return self._receiver.graph

    @property
    def authorizations(self):
        return tuple(sorted(self._authority.approvals))

    def authorize(self, operation):
        """Approve only this binding for the configured proposer."""
        self._authority.grant(self._binding(operation))

    def revoke(self, operation):
        self._authority.revoke(self._binding(operation))

    def observe(self, *, report_id, observation_id, verdict):
        """Attach a local report to this attempt. Reuse observation_id for copies."""
        if verdict not in ("support", "violate", "unknown"):
            raise ValueError("Use support, violate or unknown")
        report = Report(_name(report_id), _name(observation_id), self._reporter,
                        *self._scope, self._model, verdict)
        self._receiver.merge(EvidenceGraph([report], tools=self._tools))

    def evaluate(self, operation, *, current, controller=None):
        """Return the standard Decision with evidence, reasons and review context."""
        self._binding(operation)
        return self._receiver.review(
            self._scope, proposer=self._proposer, operation=operation,
            current=current, controller=controller,
        )
