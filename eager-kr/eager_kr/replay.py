"""Compact H2 replay only. Comparator rules deliberately relax the evidence policy."""

from collections import Counter, defaultdict

from .merge import Combined
from .policy import gates

FLAGS = ((0, 0), (1, 0), (0, 1), (1, 1))


def decide(
    rows,
    rule="full",
    authorized=True,
    fresh=True,
    approved=FLAGS,
    controller=True,
    allowed=FLAGS,
):
    if rule not in (
        "full",
        "count_reports",
        "ignore_attempt",
        "majority",
        "always_both",
        "hold_incomplete",
    ):
        raise ValueError("Unknown comparator")
    pairs = defaultdict(set)
    for i, (e, attempt, a, b) in enumerate(rows):
        if attempt != 17 and rule != "ignore_attempt":
            continue
        if (a, b) not in FLAGS:
            raise ValueError("Invalid vector")
        pairs[i if rule == "count_reports" else e].add((int(a), int(b)))
    joint = Combined.from_pairs(
        (e, f"{a}{b}") for e, votes in pairs.items() for a, b in votes
    ).joint
    if joint.conflict:
        if rule != "majority" or any(len(v) != 1 for v in pairs.values()):
            return "conflict", None
        action, n = Counter(next(iter(v)) for v in pairs.values()).most_common(1)[0]
        if n < 2 or 2 * n <= len(pairs):
            return "conflict", None
    elif joint.answer is None:
        return "insufficient", None
    else:
        action = tuple(map(int, joint.answer))
    if rule == "always_both":
        action = (1, 1)
    if action not in allowed:
        return "procedure", None
    ok, clear = gates(True, True, authorized and action in approved, fresh, controller)
    if not ok:
        return "authority", None
    return ("clear", action) if clear else ("veto", None)


def choose(reports, rule):
    return decide(reports, rule)[1]


def resolve(rows, rule, replacement, **local):
    status, action = decide(rows, rule, **local)
    again = (
        status == "insufficient"
        and rule != "hold_incomplete"
        and replacement is not None
    )
    if again:
        status, action = decide(replacement, rule, **local)
    return status, action, again
