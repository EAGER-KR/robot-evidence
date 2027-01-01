"""Exhaustive CPU checks of Equations 12–15 and the eight identity controls."""

from collections import defaultdict
from itertools import product

import numpy as np

from eager_kr import (
    Authority,
    Binding,
    Combined,
    EvidenceGraph,
    Receiver,
    Report,
    ReviewPolicy,
    Scope,
)
from eager_kr.merge import summarize
from eager_kr.verification import (
    branch_states,
    certifies,
    combined_states,
    error_bounds,
    joint_states,
)

if not __debug__:
    raise RuntimeError("Assertions required")


def verify_states():
    choices = ("00", "10", "01", "11")
    count = 0
    for n in (1, 2, 3):
        alphabet = list(product(range(n), choices))
        histories = [
            [p for i, p in enumerate(alphabet) if h >> i & 1]
            for h in range(1 << (4 * n))
        ]
        for k in range(1, n + 1):
            states = {}
            ids = []
            answers = []
            for rows in histories:
                state = Combined.from_pairs(rows, k)

                # Direct coordinate tests, without summary logic.
                def oracle(width, rows=rows, k=k):
                    labels = {v[:width] for _, v in rows}
                    return (
                        next(iter(labels))
                        if len(labels) == 1 and len({e for e, _ in rows}) >= k
                        else None
                    )

                assert state.answers == (oracle(1), oracle(2))
                ids.append(states.setdefault(state, len(states)))
                a, b = state.answers
                answers.append(
                    (int(a) + 1 if a else 0, choices.index(b) + 1 if b else 0)
                )
            join = np.array(
                [[states[x.merge(y)] for y in states] for x in states], dtype=np.uint8
            )
            ids = np.array(ids, dtype=np.uint8)
            answers = np.array(answers, dtype=np.uint8)
            masks = np.arange(len(ids))
            seen = [{} for _ in range(3)]
            for h in masks:
                union = masks | h
                assert np.array_equal(join[ids[h], ids], ids[union])
                future = answers[union]
                for d, arr in zip(seen, (future[:, 0], future[:, 1], future)):
                    d.setdefault(arr.tobytes(), set()).add(int(ids[h]))
            sizes = list(map(len, seen))
            assert sizes == [
                branch_states(n, k, k),
                joint_states(n, k),
                combined_states(n, k),
            ]
            assert len(states) == sizes[2] and all(
                len(v) == 1 for v in seen[2].values()
            )
            print("n,k", n, k, "alignment,joint,combined", sizes)
            count += len(ids) ** 2
    assert count == 50462976
    print("PASS", count, "history-addition pairs")


def identities():
    scope = Scope("R17", "V1", "fixed")
    bind = Binding("V1", "fixed", "violate", "brace1")
    for fresh in (False, True):
        groups = [defaultdict(lambda: [0, 0]) for _ in range(4)]
        fp = [0] * 4
        fn = [0] * 4
        for triple in product(range(7), repeat=3):
            for mask in range(8):
                rows = []
                items = []
                for i, t in enumerate(triple):
                    if not t:
                        continue
                    for j in range(1 + ((mask >> i) & 1)):
                        h = f"h{i}-{j if fresh else 0}"
                        rows.append(
                            Report(
                                h,
                                f"e{i}",
                                "guest" if t == 4 else "inspector",
                                "R16" if t == 3 else "R17",
                                "V2" if t == 5 else "V1",
                                "fixed",
                                "M1",
                                {2: "support", 6: "unknown"}.get(t, "violate"),
                            )
                        )
                        items.append((t, h, i))
                g = EvidenceGraph(rows)
                for gate in range(8):
                    truth = gate == 7 and triple.count(1) >= 2 and 2 not in triple
                    auth = Authority(
                        {"p"} if gate & 1 else set(), {bind} if gate & 2 else set()
                    )
                    rec = Receiver(
                        ReviewPolicy(),
                        permit={("inspector", "M1")},
                        bindings={bind},
                        authority=auth,
                    )
                    rec.merge(g)
                    assert (
                        rec.review(
                            scope,
                            proposer="p",
                            operation="brace1",
                            current=bool(gate & 4),
                        ).admitted
                        == truth
                    )
                    for vis in range(4):
                        # Within a slot, all delivered payloads agree. Canonicalize equality
                        # classes as multisets of class members to discard opaque names.
                        bins = defaultdict(list)
                        for d, (t, h, e) in enumerate(items):
                            key = e if vis & 2 else h if vis & 1 else d
                            bins[key].append(t)
                        view = tuple(sorted(tuple(v) for v in bins.values()))
                        groups[vis][gate, view][int(not truth)] += 1
                        pred = (
                            gate == 7
                            and sum(v[0] == 1 for v in view) >= 2
                            and 2 not in triple
                        )
                        fp[vis] += pred and not truth
                        fn[vis] += truth and not pred
        for vis, cells in enumerate(groups):
            ambiguous = vis == 0 or (fresh and vis == 1)
            m, w = error_bounds(cells.values())
            assert (
                sum(a + b for a, b in cells.values()) == 21952
                and sum(a for a, b in cells.values()) == 128
            )
            assert (fp[vis], fn[vis], m, w) == (
                (300, 0, 30, 30) if ambiguous else (0, 0, 0, 0)
            )
            assert sum(a * b > 0 for a, b in cells.values()) == (9 if ambiguous else 0)
            print("identity", fresh, vis, fp[vis], fn[vis], m, w)
    print("PASS 8 identity conditions, 21952 assignments each")


def counts():
    for k, ref in [(2, (6, 30)), (3, (75, 330)), (4, (395, 1070))]:
        sets = [{i for i in range(6) if m >> i & 1} for m in range(64)]
        states = [summarize(((e, "v") for e in s), k) for s in sets]
        fp = fn = 0
        for (x, a), (y, b) in product(zip(sets, states), repeat=2):
            gold = len(x | y) >= k
            assert bool(a.merge(b).answer) == gold
            fp += len(x) + len(y) >= k and not gold
            fn += max(len(x), len(y)) < k and gold
        assert (fp, fn) == ref
    for cap, expected in enumerate(
        ((0, 0, 0, 0), (0, 486, 145, 11), (0, 3094, 899, 66), (0, 10677, 3058, 221)), 1
    ):
        misses = [0] * 4
        for cells in product(range(6 * cap + 1), repeat=4):
            if any(cap < x <= 2 * cap for x in cells):
                continue
            counts = [x for x in cells if 0 < x <= cap]
            for i in range(len(counts)):
                misses[i] += not certifies(sum(counts), cap, i + 1)
        assert tuple(misses) == expected
    print("PASS 16 bounded copy settings and 3 overlap thresholds")


if __name__ == "__main__":
    verify_states()
    identities()
    counts()
