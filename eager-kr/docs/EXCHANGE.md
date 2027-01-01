# Evidence exchange and minimum state

[Quickstart](../README.md) · [API](API.md) · [Validation](VALIDATION.md)

For general scalar applications use [ObservationGraph JSON](STUDIO.md#file-formats-and-replay) and the [warehouse tutorial](https://eager-kr.github.io/robot-evidence/learn.html#lesson-8). The symbolic research profiles below omit raw measurements and local review data.

## Choose what to preserve

Suppose a receiver requires two distinct acquisitions. A single observation can leave the same current answer as a disagreement. The distinction matters when another observation arrives.

| History | Joint answer now | After B recommends 11 |
| --- | --- | --- |
| A recommends 00 and 11 in separate reports | Hold | Hold because conflict persists |
| A recommends 11 only | Hold | Admit 11 if the other gates pass |

Run `python examples/hidden_loss.py` to compare the summaries. The original graph grid contained 588 deliveries where overwriting a verdict preserved all current answers but altered a future decision. The validation script searches for a concrete distinguishing addition for each delivery.

## Merge facts after validation

```python
from eager_kr import Combined

left = Combined.from_pairs([("cam:1", "00")], k=2)
right = Combined.from_pairs([("cam:2", "01")], k=2)
assert left.merge(left) == left
assert left.merge(right) == right.merge(left)
assert left.merge(right).answers == ("0", None)
```

The first answer says the alignment coordinate has unanimous support for leaving the alignment unchanged. The second withholds the joint choice because the two reports disagree about bracing. A component decision does not authorize a motion.

For a single query, `summarize([(acquisition, label), ...], k=2)` yields a `Summary`. Its `answer` is the reached label or `None`. Inspect `conflict` to distinguish contradiction from insufficiency. Before threshold, retain each distinct acquisition. Once a label reaches threshold, a marker suffices. Contrary evidence is absorbing under union. For fixed scope, fixed labels, stable validation and a common threshold, merging is associative, commutative and idempotent.

For complete two-bit recommendations and all overlapping extensions, let S be the sum of binomial coefficients C(n,i) for i from zero through k−1. Alignment requires 2 + 2S states, joint selection 2 + 4S, and answering both 2 + 6S. At n = 3 and k = 2 the minima are 10, 18 and 26. These count distinguishable decision states. Python object sizes and the cost of validating raw evidence are separate quantities.

Use `Combined.from_pairs` only for already validated pairs in the same scope. A summary cannot detect a later dispute over a report ID or support arbitrary retractions. Explicitly check the shared namespace, scope and policy before merging. For separately received messages that might disagree on a report ID, use `eager_kr.merge.merge_validated(left, right, scope, permit, k=2)` with the two **raw report sequences**. It validates the whole union before computing each side's summary. Retain raw records for every future revalidation. Use `Receiver.review` separately to check local authority.

## Exchange profiles

The optional adapters cover the shared H2 vocabulary. They carry the two scalar tool references, report identity, acquisition identity, scope, issuer, model and verdict. Delivery nodes preserve repeated reports. Local permissions never travel in a message. The procedure header uses V1 and the fixed-socket assumption. Other attempt and version fields remain available for detecting stale or disputed reports. The receiver supplies joint bindings locally.

| Format code | Filename extension | Model |
| --- | --- | --- |
| `nt` | `.nt` | RDF N-Triples |
| `json-ld` | `.json-ld` or `.jsonld` | Expanded JSON-LD over the same RDF graph |
| `graphml` | `.graphml` | Directed property graph |

```python
from eager_kr import EvidenceGraph, Report
from eager_kr.exchange import decode

r = Report("h1", "cam:7", "inspector", "R17", "V1", "fixed", "M1", "10")
original = EvidenceGraph([r, r])
mid = decode(original.encode("nt"), "nt")
received = decode(mid.encode("graphml"), "graphml")
assert received == original
```

Use `EvidenceGraph.load(path)` for a file with one of the extensions above. Codes `json-ld` and `jsonld` are equivalent. Identifiers use letters and digits in ASCII plus underscore, colon, at sign, period, tilde and hyphen. Avoid path components `.` and `..`. Use a source namespace that remains stable on forwarding.

Run `python examples/exchange.py` to exercise all six directed translations. A shared identifier with inconsistent authenticated payloads invalidates both assertions even if only one has the requested scope. Omitting a report can conceal disagreement. Successful translation alone establishes no completeness guarantee.

## Trust boundary

Use data produced by a trusted peer under this exact closed profile. The parsers are research adapters. They provide no signature verification, authorization transport, ontology alignment, unit conversion, resource isolation or network protocol. Do not expose these parsers directly to hostile input. Do not infer a physical action from an unreviewed summary.
