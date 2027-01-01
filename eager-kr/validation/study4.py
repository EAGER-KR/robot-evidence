"""Reproduce Study 4 from synthetic inputs only. Run from the installed checkout.

The six conversions are factored out of the decision loop. Each unique record
is checked for exact equality after every required codec round trip. This
justifies reusing the logical results by route. No latency is measured here.
"""
import argparse
import csv
from collections import Counter, defaultdict
from itertools import permutations, product
from pathlib import Path

from eager_kr import Combined, EvidenceGraph, Report, Scope
from eager_kr.merge import merge_validated

SCOPE = Scope("R17", "V1", "fixed")
PERMIT = {("inspector", "M1")}
CODES = ("00", "10", "01", "11")
CHANNELS = ("intact", "reverse", "duplicate", "omit_first", "no_sender",
            "opposed", "stale", "dispute")
RULES = ("exact", "rename", "collapse", "default_attempt", "last_wins",
         "sum", "max", "local_only")
QUERIES = ("aligned", "realign", "joint")
EXPECTED = [(0, 0), (564, 492), (4148, 2444), (660, 7960),
            (24924, 0), (540, 0), (0, 900), (168, 492)]
EFFECTS = [(0, 0), (0, 0), (0, 0), (1676, 132), (5792, 360),
           (0, 1512), (5792, 360), (2168, 300)]


def record(values):
    return tuple(Report(f"H{i}-{v}", f"cam:{i}", "inspector", *SCOPE, "M1", v)
                 for i, v in enumerate(values) if v)


SIDES = [record(t) for t in product(("",) + CODES, repeat=3) if any(t)]
ADDITIONS = [tuple((r.e, r.sign) for r in side) for side in SIDES]


def variants(a):
    t = a[0]
    flipped = t.sign.translate(str.maketrans("01", "10"))
    return (a, a[::-1], a + a, a[1:], (),
            a + (t._replace(h="other-" + t.h, sign=flipped),),
            tuple(r._replace(h="old-" + r.h, attempt="R16") for r in a),
            (t._replace(attempt="R16"),) + a[1:])


def transforms(a):
    return (a, tuple(r._replace(h="peer-" + r.h, e="peer:" + r.e) for r in a),
            tuple(r._replace(e="merged") for r in a),
            tuple(r._replace(attempt="R17") for r in a))


def valid(rows):
    # Independent centralized evaluator, retaining order for last-write control.
    freq = Counter(r.h for r in set(rows))
    return [(r.e, r.sign) for r in rows
            if freq[r.h] == 1 and r[2:7] == ("inspector", "R17", "V1", "fixed", "M1")]


def oracle(pairs, enough=None):
    if enough is None:
        enough = len({e for e, _ in pairs}) >= 2
    if not enough:
        return False, False, None
    labels = {v for _, v in pairs}
    bits = {v[0] for v in labels}
    return bits == {"0"}, bits == {"1"}, next(iter(labels)) if len(labels) == 1 else None


def controls(left, right, changes, votes, reverse):
    a, j = merge_validated(left, right, SCOPE, PERMIT).answers
    yield a == "0", a == "1", j
    resident = left if reverse else right
    for changed in changes[1:]:
        yield oracle(valid(changed + resident))
    yield oracle(list(dict(votes).items()))
    freq = Counter(r.h for r in set(left + right))
    counts = [len({r.e for r in side if freq[r.h] == 1 and r.attempt == "R17"})
              for side in (left, right)]
    yield oracle(votes, sum(counts) >= 2)
    yield oracle(votes, max(counts) >= 2)
    yield oracle(valid(left) + valid(right))


def witnesses(votes):
    short = list(dict(votes).items())
    complete_state = Combined.from_pairs(votes)
    short_state = Combined.from_pairs(short)
    if complete_state == short_state:
        return 0
    if oracle(votes) != oracle(short):
        return 1
    for addition in ADDITIONS:
        if oracle(votes + list(addition)) != oracle(short + list(addition)):
            update = Combined.from_pairs(addition)
            assert complete_state.merge(update).answers != short_state.merge(update).answers
            return 2
    raise AssertionError("No distinguishing addition")


def check_codecs(rows):
    from eager_kr.exchange import decode, formats
    for messages in rows:
        g = EvidenceGraph(messages)
        for fmt in formats:
            assert decode(g.encode(fmt), fmt) == g
    # Every source decoder returns the original value. For any target, its
    # input therefore equals the value tested above, including transformed rows.
    return list(permutations(formats, 2))


def evaluate(logical=False):
    assert len(SIDES) == 124
    grid = defaultdict(lambda: [0, 0, 0, 0])
    delivery = [[0, 0] for _ in CHANNELS]
    loss = Counter()
    hidden = Counter()
    distinct = set()
    totals = [[0, 0] for _ in RULES]
    records = set(SIDES)
    n = admitted = 0
    for sender in SIDES:
        xs = {r.e for r in sender}
        for ci, msg in enumerate(variants(sender)):
            changes = transforms(msg)
            records.update(changes)
            reverse = ci == 1
            for resident in SIDES:
                ys = {r.e for r in resident}
                overlap = "full" if xs == ys else "partial" if xs & ys else "disjoint"
                left, right = (resident[::-1], msg) if reverse else (msg, resident)
                records.add(left)
                votes = valid(left + right)
                truth = oracle(votes)
                original = oracle(valid(sender + resident))
                n += 1
                admitted += sum(map(bool, truth))
                kind = witnesses(votes)
                loss[kind] += 1
                if kind == 2:
                    hidden[ci] += 1
                    short = list(dict(votes).items())
                    distinct.add((frozenset(votes), frozenset(short)))
                    assert len(short) == 1
                    e, label = short[0]
                    new = [(next(x for x in ("cam:0", "cam:1", "cam:2") if x != e), label)]
                    assert oracle(votes + new) != oracle(short + new)
                for old, new in zip(original, truth):
                    delivery[ci][0] += int(bool(new) and not old)
                    delivery[ci][1] += int(bool(old) and not new)
                    assert not (old and new and old != new)
                for ri, result in enumerate(controls(left, right, changes, votes, reverse)):
                    for q, (ref, got) in enumerate(zip(truth, result)):
                        assert not (ref and got and ref != got)
                        cell = grid[overlap, CHANNELS[ci], RULES[ri], QUERIES[q]]
                        cell[0] += 1
                        cell[1] += int(bool(ref))
                        if ref != got:
                            error = int(bool(ref))
                            cell[2 + error] += 1
                            totals[ri][error] += 1
    print("Deliveries, admissions, changed now, changed later:", n, admitted, loss[1], loss[2])
    print("False admissions and misses:", totals)
    assert (n, admitted, loss[1], loss[2]) == (123008, 24860, 19276, 588)
    assert len(distinct) == 48
    assert [hidden[i] for i in range(8)] == [36, 36, 36, 144, 0, 48, 0, 288]
    print("One further observation suffices:", sum(hidden.values()), "deliveries,",
          len(distinct), "distinct pairs", dict(zip(CHANNELS, map(hidden.__getitem__, range(8)))))
    assert list(map(tuple, totals)) == EXPECTED
    assert list(map(tuple, delivery)) == EFFECTS
    assert len(grid) == 576
    routes = [("logical", "logical")] if logical else check_codecs(records)
    print("PASS", len(routes), "routes,", len(grid)*len(routes), "cells,",
          n*3*len(RULES)*len(routes), "comparisons")
    return routes, grid


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--logical", action="store_true", help="Skip optional codecs")
    parser.add_argument("--csv", type=Path, help="Write the counts to a new file")
    args = parser.parse_args()
    routes, grid = evaluate(args.logical)
    published = Path(__file__).resolve().parents[2] / "study4.csv"
    if published.is_file():
        with published.open(encoding="utf8", newline="") as stream:
            reader = csv.reader(stream)
            next(reader)
            rows = list(reader)
        assert len(rows) == len(grid)
        assert {tuple(r[:4]): list(map(int, r[4:])) for r in rows} == dict(grid)
        print("PASS all published per-direction rows")
    if args.csv:
        with args.csv.open("x", newline="", encoding="utf8") as out:
            writer = csv.writer(out)
            writer.writerow(("source", "target", "overlap", "delivery", "rule",
                             "query", "decisions", "reference_admits", "false_admits", "misses"))
            for route in routes:
                for key, values in sorted(grid.items()):
                    writer.writerow((*route, *key, *values))
