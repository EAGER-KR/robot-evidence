"""Validate globally, then project admissible reports onto acquisition identities."""

from .graph import Scope


def validate(rows, scope, permit):
    unique = {}
    disputed = set()
    for r in rows:
        if unique.setdefault(r.h, r) != r:
            disputed.add(r.h)
    accepted = []
    rejected = {}
    for h, t in unique.items():
        if h in disputed:
            rejected[h] = "disputed report ID"
        elif t[3:6] != scope:
            rejected[h] = "wrong scope"
        elif (t.issuer, t.model) not in permit:
            rejected[h] = "unpermitted issuer or model"
        elif t.sign == "unknown":
            rejected[h] = "unresolved"
        else:
            accepted.append(t)
    return tuple(sorted(accepted)), tuple(sorted(rejected.items()))


DEFAULT_SCOPE = Scope("R17", "V1", "fixed")


def evidence(rows, scope=DEFAULT_SCOPE, permit=frozenset({("inspector", "M1")})):
    good, _ = validate(rows, scope, permit)
    if any(r.sign not in ("support", "violate") for r in good):
        raise ValueError("Scalar verdicts required")
    return tuple(
        frozenset(r.e for r in good if r.sign == sign)
        for sign in ("support", "violate")
    )
