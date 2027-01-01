"""Finite-population bounds and decision-state counts (Equations 12–15)."""

from math import comb


def _terms(n, k):
    if type(n) is not int or type(k) is not int or not 1 <= k <= n:
        raise ValueError("Require 1 <= k <= n")
    return sum(comb(n, i) for i in range(k))


def branch_states(n, k_plus, k_minus):
    return 2 + _terms(n, k_plus) + _terms(n, k_minus)


def joint_states(n, k, d=4):
    if type(d) is not int or d < 2:
        raise ValueError("Need two or more complete choices")
    return 2 + d * _terms(n, k)


def combined_states(n, k):
    return 2 + 6 * _terms(n, k)


def error_bounds(classes):
    m = w = 0
    for yes, no in classes:
        if yes < 0 or no < 0:
            raise ValueError("Weights must be nonnegative")
        m += min(yes, no)
        if no:
            w += yes
    return m, w


def certifies(deliveries, cap, k):
    """The cap includes every redelivery and reassertion counted by the receiver."""
    if (
        any(type(i) is not int for i in (deliveries, cap, k))
        or deliveries < 0
        or min(cap, k) < 1
    ):
        raise ValueError("Invalid multiplicity or threshold")
    return deliveries > cap * (k - 1)
