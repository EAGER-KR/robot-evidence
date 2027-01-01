# Validation record · EAGER

[Quickstart](../README.md) · [API](API.md) · [Exchange](EXCHANGE.md)

## Version 0.3.0 interface checks

Run `python -m unittest discover -s tests -v` from eager-kr with Node 18+ available. The suite runs ten course examples and solutions, checks graph exchange, local replay, measured disputes, permission scope and compares the browser evaluator with Python over 1,729 snapshots. The grid has nine sign pairs, two grant states, two freshness flags, three controller inputs, two requests and eight delivery prefixes, plus one measured seal review. It exercises an exported Python script. This finite regression check does not establish equivalence for all inputs or assess usability with independent participants.

Rebuild the tutorials from a checkout with an installed package using `python validation/course.py`. The build executes first_review.py, verifies every recorded step against a full run, checks agent_review.py with and without permission and writes guide.html and agent.html. It also rebuilds the optional ten-example notebook and inspect_line.py. Each exercise runs in its lesson's namespace in a temporary directory.

## Version 0.2.0 diagnostics

Run `python examples/start.py` for the first decision. The tests also cover custom tools, conflict, revocation, controller veto and post-selection substitution. The Study 4 verifier reconstructs 48 distinct pairs from 588 deliveries and tests whether one additional observation separates each pair. The substitution diagnostic uses the published state counts and the replay rule. It does not rerun MuJoCo or alter archived decisions.

## Public checks

From the repository root, use Python 3.10–3.13 in a fresh virtual environment. The validation extra pins the graph and numerical dependencies used in the study. Leave Python assertions enabled.

```bash
cd eager-kr
python -m pip install '.[validation]'
python -m unittest discover -s tests -v
python examples/hidden_loss.py
python examples/exchange.py
python validation/theory.py
```

The examples, tests and exhaustive checks use synthetic inputs. The last command enumerates all common additions for up to three acquisition identifiers, then checks identity, multiplicity and overlap. The scripts require only CPU after installation.

For a single local run of the Python and Node checks, use `bash validation/check.sh` from `eager-kr/` with Node 18+ on the search path. The 0.1.1 check in the original CPU Codespace passed all 20 tests, including revocation and controller context. We compared the four count columns of all 3,456 reconstructed cells against the archive and found no differences. The [per-direction CSV](../../study4.csv) contains the 576 distinct rows reused by the six routes.

## Synthetic graph exchange

Run `python validation/study4.py --csv study4.csv` with the exchange extra to generate all 3,456 rows. Supply a new filename for each run. The core-only alternative `python validation/study4.py --logical` checks 576 rows without testing codecs. Both paths use 124 synthetic records per agent. Eight channel conditions generate 123,008 deliveries. Each rule is evaluated for two alignment decisions and a joint choice against an independent centralized implementation. The verifier searches all candidate additions until it finds a witness for each of the 588 hidden differences. It checks all eight aggregate error pairs, the effects of delivery changes relative to intact evidence, and the number of changed decisions.

The public reconstruction exploits the shared vocabulary. It checks exact encode/decode equality for every distinct input, including transformed records, in all three encodings. Thus the output of each source round trip is the same input tested for the target. The logical grid is calculated once and reused for each of the six ordered paths. This reproduces the counts without measuring interprocess latency or treating the six paths as independent observations. The original timing protocol and archived H2 replay remain separate.

## Original 0.1.0 comparison

The paper used [0.1.0](https://github.com/EAGER-KR/robot-evidence/tree/6cf0a01bff9dd2619b3dd572764348cd4b248d7c/eager-kr). The first four rows below have public checks. Version 0.1.1 adds two context tests. The remaining rows report checks from the original pilot environment. Those drivers use private archives and are excluded from this distribution along with the per-trajectory data. The [public study scripts](../../README.md#reproduction-map) cover the three original enumerations and the H2 aggregates.

| Driver | Reference | Result |
| --- | --- | --- |
| `tests` | Expected grants, invalidations, controller checks, merge laws, formats and guide snippets | 18 tests passed with exchange dependencies |
| `validation/theory.py` | Future answers from directly enumerated unions | 50,462,976 history–addition pairs. Alignment, joint and combined counts all matched. |
| `validation/theory.py` | Report redelivery versus reassertion, with four identity views | Eight conditions of 21,952 assignments each. At zero false admissions, hiding acquisition identity under reassertion costs 30 of 128 eligible cases. |
| `validation/theory.py` | Bounded deliveries and overlapping sets | All 16 cap and threshold settings plus 4,096 ordered set pairs at each of three thresholds |
| `validation/receiver.py` | Context gates and archived reference decisions | 14,336 context assignments and 1,080 end-to-end receiver requests matched |
| `validation/baseline.sh` | Pinned JavaScript and Python studies, including the original 1,048,576 branch comparisons | All 16 result files matched. CSV and text were compared bytewise, JSON by value, graph examples by decoded content. |
| `validation/grid.sh` | Independent centralized oracle, six directed conversions and seven deliberately faulty controls | 3,456 matrix cells, 192 state cells and 72 delivery-effect cells matched |

The baseline driver reruns original enumeration and sensitivity scripts as controls. It substitutes the library for the scalar evidence, review, compact replay and graph codec modules in a disposable copy. The grid driver keeps the original centralized oracle and faulty controls. Only the complete distributed path uses the library merge. Negative controls are expected to make errors. The two independent verification scripts also exercise the library directly.

## Results and interpretation

**Selector.** The prior last-write implementation differed from the reference on 3,168 of 22,621 ordered streams. EAGER agreed on every stream and passed 147,456 additional checks. The frozen replay CSV for all 6,480 policy decisions matched byte for byte.

**Exchange.** Each route reused the same 123,008 deliveries. All 369,024 decisions per complete route agreed with centralized review of delivered evidence. The eight rules across six directions produced 17,713,152 comparisons. The experiment also matched 6,480 cross-format evaluations of 1,080 archived reference cases. Those evaluations reuse the H2 outcomes. In a separate scalar check, all 263,424 reviews, 526,848 clearances and 444 edge-case checks passed.

**Hidden loss.** Keeping the last report changed 19,864 decision states and 19,276 current decision tuples. For each of the other 588 deliveries the verifier found an additional set of validated recommendations that separated the two answers. This uses a fixed validation policy. Adding a disputed raw report would require revalidation.

**Timing.** A fresh two-process run checked all 6,912 uncached transfers against the same jobs, byte lengths and decision differences. For the 1,728 complete transfers the first validation run measured median combined CPU time of 3.26 ms and median elapsed time of 3.28 ms. A second pass measured 5.37 ms CPU and 5.58 ms elapsed for the same transfer set. Archived medians were 3.09 and 3.11 ms. Wall time, CPU time and process metadata vary by run. No equality test is applied to these fields. All components were local to one two-core Codespace.

**Physical outcomes.** The 720 archived responses cover four motion choices on each of 180 states. Both always applying both interventions and choosing selectively completed all 180 current-evidence insertions. Selection used 210 instead of 360 component interventions. Reversing neither, alignment, bracing or both flags in stale recommendations yielded 180, 60, 90 and 30 successes. The paired 30-seed bootstrap reproduced the reported reduction in carriage travel of 7.73 mm (95% interval 7.52–7.93) and in probe impulse of 19.30 N s (19.22–19.38). Replaying a trajectory verifies decisions and derived outcomes. It supplies no new hardware measurements, independent sensors or simulation trajectories.

## Provenance and limits

- Pinned study scripts `df82b1c99109424dfe8bd50195783f741c22e4a5`.
- Python 3.12.11, NumPy 2.2.6, RDFLib 7.1.4, pyparsing 3.2.3, NetworkX 3.4.2 and Node 22.20.0. The pinned RDFLib JSON-LD parser emits an internal deprecation warning. Round trips passed with these versions.
- No GPU, external inference, new physics simulation or API credits are required. The shared vocabulary is fixed. A faithful decoder can still admit an operation if contrary evidence was never delivered.
