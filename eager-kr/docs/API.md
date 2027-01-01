# Policy and Python API

[Quickstart](../README.md) · [Exchange](EXCHANGE.md) · [Validation](VALIDATION.md)

## Choose an interface

Start with [Scenario and inspectable graphs](STUDIO.md) for new scalar applications. Use the older Eager adapter for one trusted reporter, model, procedure, attempt and proposer. It creates a scalar Receiver with no grants, derives the planned and recovery tool names, and returns a standard Decision. Use `authorize(operation)` and `revoke(operation)` for exact local grants, `observe(report_id=..., observation_id=..., verdict=...)` for scoped input, and `evaluate(operation, current=..., controller=None)` for review. The first two IDs name the assertion and its underlying observation respectively.

Use the lower-level Receiver below to validate reports across scopes or sources and for component or joint queries. Preserve the original metadata on every report.

## Input contract

A scope identifies a particular attempt, procedure version and assumption. A report asserts a verdict for an acquisition within that scope. Two distinct acquisitions can have identical readings. Multiple reports can cite one acquisition. Neither identifier establishes statistical independence.

All types below are exported by `eager_kr` unless qualified. Use nonempty strings for the following fields.

| Constructor | Meaning |
| --- | --- |
| `Scope(attempt, version, assumption)` | Exact scope used by the validity filter |
| `Report(h, e, issuer, attempt, version, assumption, model, sign)` | Authenticated assertion with report ID `h` and acquisition ID `e` |
| `Binding(version, assumption, label, operation)` | One versioned choice in the local procedure |
| `EvidenceGraph(reports=(), tools=('approach1','brace1'))` | Immutable ordered deliveries with a planned tool and a fallback |
| `Authority(proposers=set(), approvals=set())` | Receiver-local proposer identities and exact grants. Each instance owns its default sets. |
| `ReviewPolicy(min_acquisitions=2)` | Positive integer threshold. Any contrary definite evidence blocks admission. |

Use one authority instance per receiver. A grant applies to the exact procedure binding. Proposer permission is checked independently. `grant(binding)` adds approval and `revoke(binding)` removes it. Granting each component separately gives no permission for their combination. Keep this object outside messages from other agents.

## Review a request

Construct `Receiver(policy, *, permit, bindings, authority)`. The receiver snapshots the allowed issuer and model pairs in `permit` and the versioned procedure choices in `bindings`. It consults the supplied authority object on every review. For each local procedure choose the matching tool pair on the graph. Use a fresh receiver when changing the procedure configuration or replacing a snapshot.

1. `receiver.merge(graph)` appends deliveries. Incompatible tool pairs raise `ValueError`. `left.merge(right)` on two graphs returns a new graph without modifying either input.
2. `receiver.review(scope, *, proposer, operation, current, query='scalar', controller=None)` recomputes validity across the full record. A disputed report ID loses all its conflicting payloads, including a payload for a different attempt. Exact repetitions collapse. Scope and issuer permission are checked before projecting onto acquisitions. Unresolved reports supply no vote.
3. The receiver checks unanimity, the count of distinct acquisitions, the local procedure binding, the proposer and approval, and the caller's freshness flag. Set `current=True` only when the local readings are current. A missing controller result leaves the request at review. Explicit clearance requires the boolean `True`.

| Query | Accepted definite report values | Binding label |
| --- | --- | --- |
| `scalar` | `support` or `violate` | Same as verdict. Tool must match the planned or fallback entry. |
| `alignment` | `00`, `01`, `10`, `11` | First character, `0` or `1` |
| `joint` | Same four vectors | Complete vector. `00` means insert without intervention. |

The first bit requests realignment and the second requests bracing. Joint choices use the local binding table. The graph's two scalar tools cannot encode all four alternatives. Supply `unknown` for an unresolved observation. Mixing scalar and vector verdicts within a query raises `ValueError`. Incompatible incoming graphs and malformed reports are input errors. Handle exceptions before making any decision.

## Interpret the audit record

Starting with 0.1.1, every `Receiver.review` result includes an immutable `decision.context`. It records the scope, proposer, query, policy version, common threshold, permitted issuer/model pairs, applicable binding and the outcomes of the procedure, tool, proposer, grant, freshness and controller checks. The policy version identifies this implementation. The grant snapshot records membership of the requested binding at review time. It excludes unrelated grants, credentials and issuer signatures. A missing binding or grant result means there was no unique label to check. A missing tool result means the scalar tool check did not apply. A missing controller result means no result was supplied. The caller supplies booleans for freshness and the optional controller result, a Scope, and nonempty proposer and operation names.

Keep the decision alongside the raw graph used for that review. A later revocation cannot change the recorded check. Run reviews and grant changes serially. This is a local decision record, with no transactional guarantees, authentication or independent verification of the supplied inputs. Treat the snapshot as local policy data. The historical 0.1.0 result has no context field.

`Decision` is immutable. Inspect `status` before using any label. A label below threshold only describes the available evidence. The `operation` field echoes the request even when it was withheld.

| Status | admitted | cleared | Interpretation |
| --- | --- | --- | --- |
| `hold` | False | False | An evidence, procedure or authority test failed |
| `review` | True | False | Eligible for the controller check |
| `veto` | True | False | Controller rejected the motion |
| `clear` | True | True | All supplied checks passed |

`supporting_evidence` contains distinct acquisition IDs for a compatible label. `accepted_reports` lists all valid definite report IDs, including both sides of a conflict. `rejected_reports` pairs excluded IDs with reasons. `reasons` lists failed review checks and `explanation` renders them as text. The full graph remains available as `receiver.graph` for investigating disagreements.

## Research helpers

- `eager_kr.evidence.validate(rows, scope, permit)` returns the accepted assertions and exclusions. `evidence(rows, scope, permit)` returns the two scalar acquisition sets in support, violation order.
- `eager_kr.replay.decide(rows, rule='full', ...)` consumes the compact validated H2 tuples `(event, attempt, alignment, bracing)` with reference attempt 17. `resolve(rows, rule, replacement, **local)` returns status, action and a refresh flag. A refresh replaces the entire snapshot once, only on insufficient evidence. A conflict remains blocked. The remaining rules are experimental controls and deliberately violate or alter parts of the reference policy.
- `eager_kr.verification` exposes `branch_states(n,k_plus,k_minus)`, `joint_states(n,k,d=4)`, `combined_states(n,k)`, `error_bounds(classes)` and `certifies(deliveries,cap,k)`. Each class supplies eligible and ineligible weights in that order. The bounds return minimum total error and minimum missed eligible weight under zero false admissions.

A delivery count can certify the threshold only when support is absent, every counted delivery is valid and the per-acquisition cap covers **all** copies and fresh assertions. With cap two, three deliveries certify two acquisitions. If one original assertion can be retransmitted without limit, there is no such inference from three deliveries.
