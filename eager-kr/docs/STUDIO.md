# Build and inspect a review with EAGER 0.3.0

[Playground](https://eager-kr.github.io/robot-evidence/playground.html) · [Getting started](https://eager-kr.github.io/robot-evidence/guide.html) · [Agent integration](https://eager-kr.github.io/robot-evidence/agent.html) · [Notebook](course.ipynb) · [Receiver](API.md) · [Exchange profiles](EXCHANGE.md)

## Who knows what?

A source observes an event and sends a report to a receiver. The receiver runs EAGER. A proposer asks the receiver to consider an operation. The receiver checks the reports against a rule and checks its own list of permissions. Only an eligible request can go to the controller. The application supplies the response from that controller.

For example, a camera observes a package. Its report names the captured frame and gives a defect score. A warehouse supervisor asks to release the package. The receiver can see only the reports it has received. It cannot infer whether another camera has an undelivered report. The camera cannot grant the supervisor permission by sending a report. The controller may still refuse a request after the receiver finds it eligible.

Read a diagram from source to report to observation. Each arrow names a relationship. When two reports point to the same observation, they share a sampling event. Read `result.explain_reports()` to see how each report affected the count. Read `result.explain()` to understand the decision. The stable program fields are available through `result.trace()`.

## Choose the right representation

| Task | Public entry point | Main artifact |
|---|---|---|
| One condition, one model, multiple sources | `Scenario` with optional `Rule` | `Inspection` with full delivery trace |
| Construct a graph or exchange reports | `ObservationGraph`, `Observation`, `Procedure` | Evidence JSON with raw inputs |
| Multiple scopes or models, component and joint decisions | [Receiver](API.md), `EvidenceGraph`, `Authority` | Symbolic reports and `Decision` |
| Reuse a pre-0.3 single-source program | `Eager` | Symbolic `Decision`, plus `job.graph` and `job.authorizations` |

Begin with a sentence that has a testable boundary. For example, the seal is intact if its measured defect score is at most 0.05. Record a unique attempt ID and a version for the procedure. Decide which actions are appropriate on each side of that boundary. Determine who may report observations, who may propose a review and which conditions the local owner has actually authorized. A proposed action can be inappropriate even when the proposer has permission to request it under a different condition.

## A complete application

Install from the repository root with `python -m pip install ./eager-kr`. Use a fresh folder for outputs. All examples use synthetic readings and simulated permissions. The package never controls a device.

```python
from eager_kr import Procedure, Rule, Scenario

p = Procedure(attempt="lot-8", version="v1", assumption="intact",
              operation="release", recovery="reinspect", model="camera-v2",
              rule=Rule(metric="defect_score", unit="ratio", operator="<=", limit=0.05))
job = Scenario(p, sources=["east", "west"], proposer="line_lead", minimum=2)
grant = job.grant("reinspect")
job.measure("r1", "A", "east", 0.03, "ratio")
job.measure("r2", "A", "west", 0.03, "ratio")
job.measure("r3", "B", "east", 0.02, "ratio")
result = job.review("reinspect", current=True)
print(grant)
print(result.explain())
for row, contribution in zip(result.graph.rows, result.steps):
    print(row.report, row.acquisition, contribution)
assert result.candidate == "release" and result.permission == "inapplicable"
```

Expected output

```text
Authorization(proposer='line_lead', version='v1', assumption='intact', when='violate', operation='reinspect')
The requester "line_lead" asks the receiver to consider the operation "reinspect". The condition "intact" means that defect_score is at most 0.05 ratio. EAGER compares measured values with this limit. EAGER requires 2 distinct observations with the same assessment and no contrary evidence. The observations that support the condition are A, B. No observations contradict the condition. The evidence favors "release". The procedure allows "reinspect" only when the condition fails. The existing permission therefore does not apply. EAGER holds the request and does not consult the controller.
r1 A counted
r2 A same acquisition
r3 B counted
```

The grant is real within this simulation. It applies only to a violated assumption. Requesting release would require its own authorization. Use `result.permission` for the branch-aware diagnosis. The underlying `result.decision.context.grant_present` tests the exact observed label and requested operation together. That pair can be absent even with an existing grant on the other branch.

## Input contract

All classes below are exported by `eager_kr`. Positional arguments appear in constructor order. IDs are case-sensitive ASCII strings of 1–64 characters matching `[A-Za-z0-9_][A-Za-z0-9_.:@~-]{0,63}`. Keep descriptions and display labels outside IDs. Use one agreed namespace across senders. Values and limits are finite Python integers or floats in the inclusive range ±9,007,199,254,740,991. Booleans and numeric strings are invalid measurements. Comparisons use ordinary numeric precision with no tolerance. Convert to a common unit first.

| Object or field | Required type and meaning |
|---|---|
| `Rule(metric, unit, operator, limit)` | Metric and unit IDs, one of `<`, `<=`, `>`, `>=`, and a number. True yields support. False yields violation. Call `rule.interpret(value, unit)` to preview it. |
| `Procedure(attempt, version, assumption, operation, recovery, model, rule=None)` | Six IDs and an optional Rule. One run, one procedure revision, one condition, two distinct operation IDs and one interpretation method ID. The model names a method. It loads no predictor. |
| `Scenario(procedure, *, sources, proposer, minimum=2)` | Procedure, nonempty list or tuple of permitted source IDs, one permitted local proposer ID, positive integer corroboration threshold. Start a new instance for each run. Treat the configuration as fixed. |
| `Observation(report, acquisition, source, verdict, value=None, unit=None)` | Three IDs, a symbolic sign and an optional number and unit together. A measured row must agree with its rule. Use a new report ID for a new assertion, preserving the acquisition ID on every copy. |
| `Authorization(proposer, version, assumption, when, operation)` | Exact local grant with four IDs and `when` equal to `support` or `violate`. Version the policy when changing meaning. Grants last until revoked in the local scenario. No signatures, grantor authentication, expiry clock or delegation are implemented. |
| `Request(operation, current, controller=None)` | Configured operation ID, required boolean freshness and optional boolean controller result. Python None is JSON null. The caller supplies both checks and must bind them to the same request and snapshot. |

### Add evidence and manage permissions

| Call | Effect and return |
|---|---|
| `job.measure(report, acquisition, source, value, unit)` | Apply the declared rule, append one delivery and return its Observation. |
| `job.observe(report, acquisition, source, verdict)` | Append a symbolic assertion and return its Observation. Allowed strings are `support`, `violate`, `unknown`. This path trusts an external interpretation even when a numeric rule exists. |
| `job.authorization(operation)` | Construct a proposed Authorization for the correct branch. No permission changes. |
| `job.grant(operation)` or `job.grant(authorization)` | Verify the binding, add it locally and return the grant. Repetition is idempotent. `job.authorizations` lists the active grants. |
| `job.revoke(operation)` | Remove the matching grant if present. Returns None. |
| `job.review(operation, *, current, controller=None)` | Evaluate the whole graph, returning an immutable Inspection. Later changes leave this snapshot intact. |
| `job.history(operation, *, current, controller=None)` | Tuple of Inspections, starting empty and ending with all deliveries. Reuses today's local settings. Revalidates every prefix, so use small traces. |

### Work directly with the graph

`ObservationGraph(procedure, rows=())` validates the input and retains delivery order. `g.add(row)` and `g.merge(other)` return new immutable graphs. Assign their return values. `job.receive(g)` merges into the job and returns its new graph. It requires the exact same procedure, including the rule, and carries no permission. Authenticate the sender before ingestion. Do not recreate incoming reports under a different scope or infer trust from source names.

| View | Meaning |
|---|---|
| `job.graph.rows` | Ordered Observation tuple including excluded reports. `[vars(row) for row in job.graph.rows]` gives tabular records for a dataframe. |
| `g.nodes()`, `g.edges()` | Sorted typed node IDs and directed triples (subject, relationship, object). `delivery/1` is the first arrival in this snapshot. Use report and acquisition IDs across snapshots. |
| `g.evidence()` | Symbolic EvidenceGraph projection for advanced inspection. It drops raw measurements. Review original graphs first because this projection can hide a raw-value dispute. |
| `g.svg()`, `g.render(path)` | SVG text or a UTF-8 file showing the source-to-verdict paths. Display the graph directly in Jupyter. |

An attempt uses a version that checks an assumption. Support and violation edges point to the planned operation and recovery. A source sends a delivery that cites an acquisition, identifies a report, names its model and asserts a sign about the assumption. A measured delivery also links to its numeric value and unit. These edges are derived from the portable rows. Submission through a graph is equivalent to adding the same deliveries in order. Authority remains local.

### Read an Inspection

1. Validate the full history. Reusing a report ID with a different payload invalidates every copy, including differing raw measurements with the same sign. A source outside the allowlist is excluded. Unknown verdicts count on neither side.
2. Inspect `result.steps` in delivery order. A valid first acquisition on each side is `counted`. Exact report repeats are `redelivery`. Another assertion about an already counted acquisition on the same side is `same acquisition`. Exclusion labels are `disputed report ID`, `unpermitted issuer or model`, and `unresolved`.
3. Compare `result.support` and `result.violate`, sorted tuples of acquisition IDs. An acquisition may appear on both sides. Any disagreement blocks both operations. Otherwise the sole nonempty side must reach the threshold. Only then does `candidate` name the evidence-backed operation. It is None earlier.
4. Compare `result.request.operation` with the candidate. Permission is `inapplicable` for a grant belonging to the other branch, `unchecked` when there is no candidate or a mismatched request without such a grant, `missing` for an unapproved matching request or `granted` when approved. Freshness is an additional gate.
5. Read `result.status`, `result.controller`, `result.reasons` and `result.explain()`. Inspect `result.decision` for the original [receiver record](API.md) and `result.authorizations` for the local snapshot. The controller input may be recorded even when its gate was never reached.

| Status | Controller | Operational interpretation |
|---|---|---|
| hold | not reached | Investigate the failed check. No referral. |
| review | pending | Eligible to ask the external controller. |
| veto | refused | External controller returned False. |
| clear | passed | External controller returned True after all other checks passed. No operation was executed. |

Malformed inputs raise ValueError for contract violations such as invalid units, IDs, inconsistent measured verdicts or incompatible graph metadata. Incorrect call signatures can raise TypeError. File errors propagate. Stop on exceptions. Restore authenticated inputs before trying again. A valid but ineligible request returns a hold with reasons.

## File formats and replay

Use UTF-8 JSON objects with unique keys. Supply every field, including explicit nulls. Use the public writers to preserve types. The examples below use relative paths and replace files of the same name.

| File | Write | Read | Contents |
|---|---|---|---|
| evidence.json | `result.graph.export(path)` | `ObservationGraph.load(path)` | `format="eager.graph/1"`, procedure object with nested rule or null, rows array of Observation objects. Field names match the input table. |
| private.json | `result.save(path)` | `Inspection.replay(path)` | `format="eager.local/1"`, graph object, sources array, proposer, minimum, grants array of operation IDs, request object and trace. Private simulation only. |
| trace.json | `json.dumps(result.trace())` | `json.loads(text)` | status, support, violate, candidate, permission, controller, steps and reasons. Arrays follow the ordering above. No replay inputs. |
| review.svg | `result.render(path)` | Browser or notebook | Private diagram of deliveries, applicable checks and decision. `result.svg()` returns text. |
| replay.py | Playground Python export | `python replay.py` | Embedded private snapshot, verification and three output files. Inspect scripts before running. |

For in-memory JSON round trips, pair `graph.to_dict()` with `ObservationGraph.from_dict(data)` and `result.to_dict()` with `Inspection.from_dict(data)`. Replay constructs an isolated scenario and compares the computed trace with the stored trace. A mismatch raises ValueError. A match establishes consistency only. It cannot verify authenticity, prove safety or grant authority in your live application. The graph can still contain sensitive observations. Share only what recipients are authorized to see.

The [playground](https://eager-kr.github.io/robot-evidence/playground.html) imports up to 250 deliveries. Loading evidence alone keeps the current trusted source list and minimum, clears grants and resets freshness. Configure these locally before import. A private review loads its own simulated settings. Only the selected prefix is exported. For signed reports spanning attempts, use the full [Receiver](API.md) history. The separate RDF and GraphML adapters implement the research profile and do not preserve the numeric extension.

## Acceptance exercise

Start in an empty folder with a domain absent from the lessons. Write down expected signs at the boundary, distinct counts for a repeated acquisition, the effect of a contradictory report and expected statuses under revoked, inapplicable and granted permissions. Then implement the domain. Inspect every path, exchange a graph, compare controller outcomes, replay an old decision after revocation and confirm that a new receiver has no grants. A successful installation alone does not establish usability.
