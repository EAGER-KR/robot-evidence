"""Minimal decision states over a fixed universe of already validated facts."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Summary:
    k: int
    label: str | None = None
    ids: frozenset | None = frozenset()

    def __post_init__(self):
        if type(self.k) is not int or self.k < 1:
            raise ValueError("k must be a positive integer")
        if self.ids is not None:
            object.__setattr__(self, "ids", frozenset(self.ids))
            if len(self.ids) >= self.k or bool(self.ids) != (self.label is not None):
                raise ValueError("Malformed subthreshold state")

    @property
    def conflict(self):
        return self.label is None and self.ids is None

    @property
    def answer(self):
        return self.label if self.ids is None else None

    def merge(self, other):
        if self.k != other.k:
            raise ValueError("Different thresholds")
        if self.conflict or other.conflict:
            return Summary(self.k, None, None)
        if self.label is None:
            return other
        if other.label is None:
            return self
        if self.label != other.label:
            return Summary(self.k, None, None)
        if self.ids is None or other.ids is None:
            return Summary(self.k, self.label, None)
        ids = self.ids | other.ids
        return Summary(self.k, self.label, ids if len(ids) < self.k else None)


def summarize(values, k=2):
    label = None
    ids = set()
    for identity, vote in values:
        if not isinstance(vote, str) or not vote:
            raise ValueError("Expected a definite label")
        if label is not None and vote != label:
            return Summary(k, None, None)
        label = vote
        if len(ids) < k:
            ids.add(identity)
    return Summary(k, label, frozenset(ids) if len(ids) < k else None)


@dataclass(frozen=True, slots=True)
class Combined:
    alignment: Summary
    joint: Summary

    @classmethod
    def from_pairs(cls, values, k=2):
        values = tuple(values)
        if any(v not in ("00", "01", "10", "11") for _, v in values):
            raise ValueError("Expected complete recommendations")
        return cls(summarize(((i, v[0]) for i, v in values), k), summarize(values, k))

    def merge(self, other):
        return Combined(
            self.alignment.merge(other.alignment), self.joint.merge(other.joint)
        )

    @property
    def answers(self):
        return self.alignment.answer, self.joint.answer


def merge_validated(left, right, scope, permit, k=2):
    """Validate the full delivery union before either local projection."""
    from .evidence import validate

    left, right = tuple(left), tuple(right)
    valid, _ = validate(left + right, scope, permit)
    keep = set(valid)

    def local(rows):
        return Combined.from_pairs(((r.e, r.sign) for r in rows if r in keep), k)

    return local(left).merge(local(right))
