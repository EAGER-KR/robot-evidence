"""Inspectable scalar applications. Receiver remains the policy evaluator."""
from dataclasses import asdict, dataclass, replace
import json
from .audit import Decision
from pathlib import Path
import re

from .authority import Authority
from .graph import Binding, EvidenceGraph, Report, Scope
from .policy import Receiver, ReviewPolicy

SIGNS = ("support", "violate")
GRAPH = "eager.graph/1"
SESSION = "eager.local/1"


def _id(value, field):
    if type(value) is not str or not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.:@~-]{0,63}", value):
        raise ValueError(f"{field} needs a stable 1-64 character ID, e.g. sample-1")
    return value


def _number(value, field):
    if type(value) not in (float, int) or not (-9007199254740991 <= value <= 9007199254740991):
        raise ValueError(f"{field} requires a finite number within the portable range")
    return value


def _keys(obj, *names):
    if type(obj) is not dict or set(obj) != set(names):
        raise ValueError(f"Expected exactly these fields: {', '.join(names)}")
    return obj


def _array(obj):
    if type(obj) is not list:
        raise ValueError("Expected a JSON array")
    return obj


def _save(path, obj):
    Path(path).write_text(json.dumps(obj, indent=2, allow_nan=False) + "\n", encoding="utf8")


@dataclass(frozen=True)
class Rule:
    metric: str
    unit: str
    operator: str
    limit: float

    def __post_init__(self):
        _id(self.metric, "metric")
        _id(self.unit, "unit")
        if self.operator not in ("<", "<=", ">", ">="):
            raise ValueError("Choose <, <=, > or >=")
        _number(self.limit, "limit")

    def interpret(self, value, unit):
        _number(value, "value")
        if unit != self.unit:
            raise ValueError(f"Expected {self.unit}, received {unit}. Convert explicitly.")
        t = self.limit
        ok = {"<": value < t, "<=": value <= t, ">": value > t, ">=": value >= t}
        return "support" if ok[self.operator] else "violate"


@dataclass(frozen=True)
class Procedure:
    attempt: str
    version: str
    assumption: str
    operation: str
    recovery: str
    model: str
    rule: Rule | None = None

    def __post_init__(self):
        for name in ("attempt", "version", "assumption", "operation", "recovery", "model"):
            _id(getattr(self, name), name)
        if self.operation == self.recovery:
            raise ValueError("Choose distinct operation and recovery IDs")
        if self.rule is not None and not isinstance(self.rule, Rule):
            raise ValueError("Expected a Rule or None")

    @property
    def tools(self):
        return self.operation, self.recovery

    def binding(self, operation):
        if operation not in self.tools:
            raise ValueError(f"Choose one of {self.tools}")
        return Binding(self.version, self.assumption, SIGNS[self.tools.index(operation)], operation)


@dataclass(frozen=True)
class Observation:
    report: str
    acquisition: str
    source: str
    verdict: str
    value: float | None = None
    unit: str | None = None

    def __post_init__(self):
        for name in ("report", "acquisition", "source"):
            _id(getattr(self, name), name)
        if self.verdict not in (*SIGNS, "unknown"):
            raise ValueError("Use support, violate or unknown")
        if (self.value is None) != (self.unit is None):
            raise ValueError("Provide both value and unit or neither")


@dataclass(frozen=True)
class ObservationGraph:
    procedure: Procedure
    rows: tuple[Observation, ...] = ()

    def __post_init__(self):
        if not isinstance(self.procedure, Procedure):
            raise ValueError("Create a Procedure first")
        object.__setattr__(self, "rows", tuple(self.rows))
        for row in self.rows:
            if not isinstance(row, Observation):
                raise ValueError("Expected Observation objects")
            if row.value is not None:
                rule = self.procedure.rule
                if not rule or rule.interpret(row.value, row.unit) != row.verdict:
                    raise ValueError(f"Check rule and measured verdict for {row.report}")

    def add(self, row):
        return replace(self, rows=(*self.rows, row))

    def merge(self, other):
        if not isinstance(other, ObservationGraph) or self.procedure != other.procedure:
            raise ValueError("Graph procedure differs. Preserve attempt, version, model, rule and operations.")
        return replace(self, rows=self.rows + other.rows)

    def to_dict(self):
        return {"format": GRAPH, "procedure": asdict(self.procedure),
                "rows": [asdict(r) for r in self.rows]}

    def export(self, path):
        _save(path, self.to_dict())

    @classmethod
    def from_dict(cls, data):
        _keys(data, "format", "procedure", "rows")
        if data["format"] != GRAPH:
            raise ValueError("Expected eager.graph/1 without local permissions")
        p = _keys(data["procedure"], *Procedure.__annotations__).copy()
        if p["rule"] is not None:
            p["rule"] = Rule(**_keys(p["rule"], *Rule.__annotations__))
        return cls(Procedure(**p), tuple(Observation(**_keys(r, *Observation.__annotations__))
                                         for r in _array(data["rows"])))

    @classmethod
    def load(cls, path):
        return cls.from_dict(json.loads(Path(path).read_text(encoding="utf8")))

    def evidence(self):
        p = self.procedure
        return EvidenceGraph(tuple(Report(r.report, r.acquisition, r.source, p.attempt,
                                          p.version, p.assumption, p.model, r.verdict)
                                   for r in self.rows), p.tools)

    def relations(self):
        p = self.procedure
        edges = [("attempt/" + p.attempt, "uses", "version/" + p.version),
                 ("version/" + p.version, "checks", "assumption/" + p.assumption)]
        for sign, tool in zip(SIGNS, p.tools):
            edges.append(("assumption/" + p.assumption, sign, "operation/" + tool))
        for i, row in enumerate(self.rows, 1):
            node = f"delivery/{i}"
            edges.extend([("source/" + row.source, "sent", node),
                          (node, "assertion", "report/" + row.report),
                          (node, "cites", "acquisition/" + row.acquisition),
                          (node, "interpretedBy", "model/" + p.model),
                          (node, row.verdict, "assumption/" + p.assumption)])
            if row.value is not None:
                edges.append((node, "measured", f"value/{row.value} {row.unit}"))
        return tuple(edges)

    def nodes(self):
        return sorted({n for a, _, b in self.relations() for n in (a, b)})

    def edges(self):
        return self.relations()

    def svg(self):
        from .drawing import diagram
        return diagram(self)

    def render(self, path):
        Path(path).write_text(self.svg(), encoding="utf8")

    def _repr_svg_(self):
        return self.svg()


@dataclass(frozen=True)
class Authorization:
    proposer: str
    version: str
    assumption: str
    when: str
    operation: str

    def __post_init__(self):
        for key in ("proposer", "version", "assumption", "operation"):
            _id(getattr(self, key), key)
        if self.when not in SIGNS:
            raise ValueError("Use support or violate")


@dataclass(frozen=True)
class Request:
    operation: str
    current: bool
    controller: bool | None = None

    def __post_init__(self):
        _id(self.operation, "operation")
        if type(self.current) is not bool or (self.controller is not None and type(self.controller) is not bool):
            raise ValueError("Use boolean current and boolean or None controller")


@dataclass(frozen=True)
class Inspection:
    graph: ObservationGraph
    request: Request
    authorizations: tuple
    sources: tuple
    decision: Decision
    steps: tuple
    support: tuple
    violate: tuple
    candidate: str | None
    permission: str
    controller: str
    reasons: tuple

    @property
    def status(self):
        return self.decision.status

    def explain(self):
        """Render the reasoning in sentences. Use trace() for stable machine fields."""
        from .drawing import explanation
        return " ".join(explanation(self))

    def explain_reports(self):
        """One explanation per delivery, including duplicates and excluded reports."""
        from .drawing import describe
        return tuple(describe(row, step) for row, step in zip(self.graph.rows, self.steps))

    def trace(self):
        return dict(status=self.status, support=list(self.support), violate=list(self.violate),
                    candidate=self.candidate, permission=self.permission, controller=self.controller,
                    steps=list(self.steps), reasons=list(self.reasons))

    def to_dict(self):
        c = self.decision.context
        return dict(format=SESSION, graph=self.graph.to_dict(), sources=list(self.sources),
                    proposer=c.proposer, minimum=c.min_acquisitions,
                    grants=[a.operation for a in self.authorizations],
                    request=asdict(self.request), trace=self.trace())

    def save(self, path):
        """Private replay input and expected derived trace. Never use as a grant."""
        _save(path, self.to_dict())

    def svg(self):
        from .drawing import diagram
        return diagram(self.graph, self)

    def render(self, path):
        Path(path).write_text(self.svg(), encoding="utf8")

    def _repr_svg_(self):
        return self.svg()

    @classmethod
    def replay(cls, path):
        return cls.from_dict(json.loads(Path(path).read_text(encoding="utf8")))

    @classmethod
    def from_dict(cls, data):
        _keys(data, "format", "graph", "sources", "proposer", "minimum", "grants", "request", "trace")
        if data["format"] != SESSION:
            raise ValueError("Expected a private eager.local/1 snapshot")
        g = ObservationGraph.from_dict(data["graph"])
        job = Scenario(g.procedure, sources=_array(data["sources"]),
                       proposer=data["proposer"], minimum=data["minimum"])
        job.receive(g)
        for op in _array(data["grants"]):
            job.grant(op)
        result = job.review(**_keys(data["request"], *Request.__annotations__))
        if result.trace() != data["trace"]:
            raise ValueError("Recomputed trace differs from saved review")
        return result


class Scenario:
    """One local scalar application, with explicit evidence and permissions."""

    def __init__(self, procedure, *, sources, proposer, minimum=2):
        self.graph = ObservationGraph(procedure)
        if not isinstance(sources, (list, tuple)) or not sources:
            raise ValueError("List at least one permitted source")
        self.sources = tuple(dict.fromkeys(_id(s, "source") for s in sources))
        self.proposer = _id(proposer, "proposer")
        self.minimum = ReviewPolicy(minimum).min_acquisitions
        _number(minimum, "minimum")
        self._grants = set()

    @property
    def authorizations(self):
        return tuple(sorted(self._grants, key=lambda a: a.operation))

    def authorization(self, operation):
        return Authorization(self.proposer, *self.graph.procedure.binding(operation))

    def grant(self, operation):
        a = operation if isinstance(operation, Authorization) else self.authorization(operation)
        if a != self.authorization(a.operation):
            raise ValueError("Authorization must match proposer, version, assumption and branch")
        self._grants.add(a)
        return a

    def revoke(self, operation):
        self._grants.discard(self.authorization(operation))

    def receive(self, graph):
        self.graph = self.graph.merge(graph)
        return self.graph

    def observe(self, report, acquisition, source, verdict):
        row = Observation(report, acquisition, source, verdict)
        self.graph = self.graph.add(row)
        return row

    def measure(self, report, acquisition, source, value, unit):
        rule = self.graph.procedure.rule
        if not rule:
            raise ValueError("Define a Rule or supply a symbolic verdict with observe()")
        row = Observation(report, acquisition, source, rule.interpret(value, unit), value, unit)
        self.graph = self.graph.add(row)
        return row

    def history(self, operation, *, current, controller=None):
        """Compare evidence prefixes under the same present local inputs."""
        return tuple(self._inspect(Request(operation, current, controller),
                                   replace(self.graph, rows=self.graph.rows[:i]))
                     for i in range(len(self.graph.rows) + 1))

    def review(self, operation, *, current, controller=None):
        return self._inspect(Request(operation, current, controller), self.graph)

    def _inspect(self, req, graph):
        p = graph.procedure
        wanted = p.binding(req.operation)
        grants = tuple(a for a in self.authorizations if a == self.authorization(a.operation))
        authority = Authority({self.proposer}, {p.binding(a.operation) for a in grants})
        receiver = Receiver(ReviewPolicy(self.minimum),
                            permit={(s, p.model) for s in self.sources},
                            bindings={p.binding(op) for op in p.tools}, authority=authority)
        # Raw values add information absent from a symbolic report. A reused
        # assertion ID with a changed value is disputed even if signs agree.
        first = {}
        disputed = {r.report for r in graph.rows if first.setdefault(r.report, r) != r}
        raw = graph.evidence()
        receiver.merge(EvidenceGraph(tuple(r for r in raw.reports if r.h not in disputed), raw.tools))
        d = receiver.review(Scope(p.attempt, p.version, p.assumption), proposer=self.proposer,
                            **asdict(req))
        bad = dict(d.rejected_reports)
        bad.update({h: "disputed report ID" for h in disputed})
        d = replace(d, rejected_reports=tuple(sorted(bad.items())))
        votes = {sign: set() for sign in SIGNS}
        seen, steps = set(), []
        for r in graph.rows:
            if r.report in bad:
                steps.append(bad[r.report])
            elif r.report in seen:
                steps.append("redelivery")
            elif r.acquisition in votes[r.verdict]:
                steps.append("same acquisition")
            else:
                votes[r.verdict].add(r.acquisition)
                steps.append("counted")
            seen.add(r.report)
        plus, minus = (tuple(sorted(votes[s])) for s in SIGNS)
        reasons = []
        candidate = None
        permission = "unchecked"
        if plus and minus:
            reasons.append("Both verdicts occur. Resolve the disagreement before proceeding.")
        elif max(len(plus), len(minus)) < self.minimum:
            need = self.minimum - max(len(plus), len(minus))
            reasons.append(f"Additional distinct acquisitions required: {need}.")
        else:
            candidate = p.tools[SIGNS.index(d.label)]
            if candidate != req.operation:
                permission = "inapplicable" if wanted in authority.approvals else "unchecked"
                reasons.append(f"Evidence favors {candidate}. {req.operation} requires {wanted.label}.")
            elif not d.context.grant_present:
                permission = "missing"
                reasons.append(f"No local grant for {self.proposer} to request {candidate}.")
            else:
                permission = "granted"
        if not req.current:
            reasons.append("Readings are stale. Recheck freshness.")
        controller = {"hold": "not reached", "review": "pending", "clear": "passed", "veto": "refused"}[d.status]
        if d.admitted:
            reasons.append({"review": "Eligible for external controller review.",
                            "veto": "The controller refused the request.",
                            "clear": "The supplied controller check passed. No action was executed."}[d.status])
        return Inspection(graph, req, grants, self.sources, d, tuple(steps), plus, minus,
                          candidate, permission, controller, tuple(reasons))
