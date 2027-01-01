# EAGER · Decision preservation for continuation and recovery

[Framework](https://eager-kr.github.io/robot-evidence/#control) · [Compare histories](https://eager-kr.github.io/robot-evidence/#preservation) · [Joint verification](https://eager-kr.github.io/robot-evidence/#joint) · [Reproduction map](README.md#reproduction-map)

## Decision query

A request $q=(r,v,a,p,b,t)$ specifies attempt, procedure version, assumption, proposer, receiver and versioned operation. Its scope is $c=(r,v,a)$. The history $H$ contains the procedure, available reports and local records. A report $h$ binds an acquisition $e$ to an issuer, scope, model version and verdict.

Validate uniqueness of the authenticated tuple for each report identifier **before** filtering by scope. Identical deliveries leave one tuple. Conflicting values invalidate that identifier. Then check scope, issuer and model permission. Project the remaining definite verdicts onto two sets of acquisition IDs $E_+$ and $E_-$. An uncertain verdict contributes to neither. Two different valid reports can place one acquisition in both sets.

For branch $s$, let $G_s$ check that the procedure specifies the requested tool. Let $L_s$ check proposer authority, approval for that version and branch, and current readings. The sign $+$ indicates continuation and $-$ indicates recovery.

$$
J_s=[|E_s|\ge k_s]\land[E_{-s}=\varnothing],\qquad
D_P(H,q)=\bigvee_{s\in\{+,-\}}(J_s\land G_s\land L_s).
$$

Clearance additionally requires the current controller decision $K_b(q,y)$ for local state $y$. A procedure edit cannot establish approval. Authorization and current readings must be rechecked before actuation. The [Figure 1 controls](https://eager-kr.github.io/robot-evidence/#control) instantiate equal thresholds. The joint explorer permits distinct thresholds.

## Present and future sufficiency

Fix policy and request. A view suffices for the present decision exactly when all histories with the same visible record have the same label. Necessity follows because a decoder sees identical inputs. Sufficiency follows by choosing the label of any representative.

For an equally weighted population, group inputs by visible record and request. Write $a_j$ and $b_j$ for the eligible and ineligible members of group $j$. Admitting with probability $p$ incurs expected error $(1-p)a_j+p b_j$. Its minimum occurs at an endpoint. With zero false admissions a group containing an ineligible input must be withheld. Thus the minimum total errors $M$ and the minimum misses under that constraint $W$ are

$$
M=\sum_j\min(a_j,b_j),\qquad W=\sum_{j:b_j>0} a_j.
$$

The equalities $M=W$ in Study 2 depend on the group composition. A group with three eligible and one ineligible member would contribute one to $M$ and three to $W$.

A summary for future exchange must preserve agreement after **every common addition** of validated evidence. At threshold two, a single violation E17 and a single violation E18 each warrant a hold. Adding E18 makes only the first history eligible. The present decision alone cannot answer the updated query.

## Minimum state for a joint decision

Assume one fixed scope, stable validation, additions by set union with arbitrary overlap, and a request isolating each branch with its other checks passing. All pairs of subsets of the $n$ identifiers are attainable, with thresholds between one and $n$.

| Evidence | Summary | Future behavior |
|---|---|---|
| Neither sign | Empty | Identity for merge |
| Both signs | Conflict | Any addition leaves a conflict |
| One sign at threshold or above | Reached marker for that sign | Same sign preserves the marker. Opposite sign creates conflict. |
| One sign below threshold, nonempty | Sign and exact ID set | Take the union of like signs, replacing it by a marker upon reaching threshold. |

$$
N_{\pm}=4+\sum_{s\in\{+,-\}}\sum_{i=1}^{k_s-1}\binom{n}{i}.
$$

The merge realizes componentwise union, hence it is associative, commutative and idempotent. The two reached states have distinct current answers. Adding a full threshold of a single sign distinguishes a set of that sign from an opposing set or conflict. It also distinguishes empty from conflict. For two different sets $A,B$ below the same threshold $k$, rename them so some $x$ lies in $A$ and outside $B$. Enlarge $B$ to a set of size $k-1$ excluding $x$. Adding that whole set to each history brings only $A$ to threshold. This separates all remaining pairs, including an empty set. At threshold one there are no nonempty subthreshold sets.

For recovery alone, any support blocks the request permanently under additions. This leaves one blocked state, one reached state and all violation sets below threshold, including empty. Six IDs and threshold four give 44 states. A fixed-length index needs six bits, excluding the dictionary, scope and audit record.

### Independent check on four IDs

[Run joint.js](joint.js) with Node or use the browser verification button. A history consists of two four-bit masks. For each history, evaluate both branch answers after each possible addition by OR on the raw masks. Independently merge the two canonical summaries. Check every merge, then map states to complete answer vectors and vectors to states. A collision in either direction fails verification.

| Required support ↓ / violations → | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|
| 1 | 4 | 8 | 14 | 18 |
| 2 | 8 | 12 | 18 | 22 |
| 3 | 14 | 18 | 24 | 28 |
| 4 | 18 | 22 | 28 | 32 |

There are 16 × 256 × 256 = 1,048,576 evaluations. This finite check checks these predictions on the stated domain.

## Alignment and joint selection

Each validated pair associates an acquisition with one of four recommendations, 00, 01, 10 or 11. The first bit specifies lateral realignment and the second bracing. The queries ask for the first bit alone and the complete recommendation. A uniform choice needs at least $k$ distinct acquisitions. Disagreement on the requested coordinates forces a hold. A 00 decision means insert without either intervention. It differs from a hold.

Let $S=\sum_{i=0}^{k-1}\binom{n}{i}$ for $1\le k\le n$. Assume fixed scope, stable validation and arbitrary overlap. Each uniform label has $S$ possible nonempty states, one for every nonempty subthreshold subset and one for saturation. Empty and conflict add two more. Alignment needs $2+2S$ states and the full choice needs $2+4S$.

**Combined state count.** Returning both answers requires $2+6S$ states. Empty and uniform joint histories already determine alignment. In joint conflict the first bits can still agree. Keep one of $2S$ uniform alignment states or the absorbing alignment conflict. Together these give $1+4S+2S+1$ states. Every additional state is reachable because different valid reports for a single acquisition may disagree on the second bit. Merging both validated summaries separately suffices. For necessity, any two distinct reachable pairs differ in one component. A common addition separating that component also separates the pair. For alignment alone any such addition can be lifted to full recommendations by choosing the second bit. The bound counts distinguishable states, independent of object size or serialization.

| IDs | Threshold | Alignment | Full choice | Both answers |
|---:|---:|---:|---:|---:|
| 1 | 1 | 4 | 6 | 8 |
| 2 | 1 | 4 | 6 | 8 |
| 2 | 2 | 8 | 14 | 20 |
| 3 | 1 | 4 | 6 | 8 |
| 3 | 2 | 10 | 18 | 26 |
| 3 | 3 | 16 | 30 | 44 |

## What the state count covers

Fix the scope, local permissions and validation outcomes. If two histories agree after every addition, they still agree after a shared update because the union of that update and any future addition is itself an allowed addition. Commutativity permits replacing either merge input by an equivalent history. Thus the equivalence classes provide a merge operation. Distinguishable histories must have different summaries. This describes information retained for these decisions, excluding the dictionary of identifiers and raw records needed to revalidate a disputed assertion.

## Distributed graph exchange

Two agents each have 124 nonempty records over three IDs. Eight delivery conditions yield 123,008 deliveries. Each supplies three decisions across two alignment branches and joint selection. Six directed conversions between N-Triples, JSON-LD and GraphML reuse these cases. The centralized reference admits 24,860 and withholds 344,164 decisions per direction. All routes share the same vocabulary. Agreement with delivered evidence cannot establish completeness.

| Rule | False admissions per direction | Misses per direction |
|---|---:|---:|
| Complete exchange | 0 | 0 |
| Rename sender identifiers | 564 | 492 |
| Collapse acquisition identifiers | 4,148 | 2,444 |
| Assume current attempt | 660 | 7,960 |
| Keep last report per acquisition | 24,924 | 0 |
| Sum local counts | 540 | 0 |
| Take maximum local count | 0 | 900 |
| Validate report IDs locally | 168 | 492 |

The last-report rule changed the summary in 19,864 deliveries and the current answer tuple in 19,276. A common addition exposed the difference in each of the other 588. For example, A reports 00 and 11. Both the full record and the abbreviated record containing only 11 initially hold. After B reports 11, the abbreviated record permits both interventions while the full record preserves the conflict. [Run this example](eager-kr/examples/hidden_loss.py).

## When the assumptions change

- **Retractions.** At threshold two, {1,2} and {1,2,3} both reach threshold. Removing 1 changes the answer only for the first. Retain underlying assertions when validation may change.
- **Reinterpretation.** Intervals [3,4] and [6,7] mm both violate a 2 mm upper limit. Raising the limit to 5 mm separates them. A stored verdict alone cannot support this change.
- **Bounded copies.** With no support, all other checks passing and every grouping feasible, at most $B$ reports per event imply that $m$ reports certify $k$ acquisitions iff $m>B(k-1)$. Packing groups of size $B$ plus a possible remainder attains the minimum event count. This certificate cannot determine future overlap.

## Simulation and replay

The fixed-base H2 uses a 5 mm probe and 9 mm bracing pad. The socket opening is 14 mm square, with 2 mm nominal clearance per side. The carriage has stiffness 500 N/m and damping 24 N s/m. A 19 mm advance from a 7 mm gap gives 12 mm nominal insertion with no slide. Bracing closes a 24 mm gap.

The model uses 950 steps of 1 ms. The load ramps over steps 300–400. The probe advances over steps 300–700. Score depth and transverse error at every sample 850–949. Integrate each tool's normal contact forces over the full trajectory. The cells in [pilot.js](pilot.js) report success counts and means, with displacement in mm and impulse in N s. Cell keys encode offset presence, load presence, realignment and bracing. The two offset directions are pooled.

For both disturbances, adding bracing to realignment reduced mean slide by 7.73 mm (95% paired interval 7.52–7.93). Adding realignment to bracing reduced probe impulse by 19.30 N s (19.22–19.38). Compute within-state differences, average both offset directions per seed and bootstrap the 30 seed means 10,000 times. The intervals describe perturbation variation. Recomputing them requires the original paired rows.

Each rule selects one of four stored responses or holds. The current pair shares one offset estimate and load notice. Stale inputs reverse offset presence and load. A copied pair repeats one ID. A conflict adds an opposing third ID. Loss of approval and controller veto always prevent selection. A refresh supplies the current pair without advancing time. Select realignment when the absolute estimated offset exceeds 2 mm and bracing when a load is announced.

For each of the 36 replay cells, selected motions equal 180 minus holds. Failures equal selections minus completions. Conditional success is undefined when every decision is a hold. Premature selections can succeed physically. The 6,480 decisions reuse 720 stored trajectories and are dependent. Public verification checks the aggregate tables, without rerunning simulation or re-estimating intervals.

## Delivery-level analysis

Among 123,008 deliveries, retaining the last report per acquisition changed a current answer in 19,276. In another 588 it preserved the current answers but discarded a disagreement. Deduplicating identical acquisition–recommendation entries within each record, with acquisition names fixed, gave **48 ordered pairs** of complete and shortened sets. Every shortened set contained a single acquisition. Adding its surviving recommendation under one other identifier exposed the discrepancy in every case. These are enumerated cases, not independent estimates of operational risk.

| Delivery condition | Hidden differences |
|---|---:|
| Intact | 36 |
| Reversed | 36 |
| Duplicate | 36 |
| Omit first | 144 |
| Omit sender | 0 |
| Opposing | 48 |
| Stale | 0 |
| Disputed ID | 288 |

Run [the verifier](eager-kr/validation/study4.py) with `--logical` after installing the core. It tests the single-addition construction independently of the search over all candidate additions.

## Interpreting the controls

Study 1 reconstructs a particular trusted record including its acquisition ID. In Study 2 a different observation may instead contribute to corroboration. In Study 4 the receiver validates the delivery union before projection. Resolving disputes can require the raw records.

In replay, the always-both control substitutes the combination after evidence selection but before procedure, permission and controller checks. The combination differs from the evidence-selected response on 120 current states, and on 120 states in each refreshed copy and stale condition. It remains subject to approval and veto. This mismatch differs from selecting before sufficient evidence arrives.
