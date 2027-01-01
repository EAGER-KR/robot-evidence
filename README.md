# EAGER: Evidence and Authority Graphs for Execution Review in Physical AI

**Kaushik Roy and Ashraf Abdul-Muumin** · MIND Lab, The University of Alabama

[Interactive companion](https://eager-kr.github.io/robot-evidence/) · [Framework](https://eager-kr.github.io/robot-evidence/#control) · [Python library](eager-kr/) · [Graph exchange](https://eager-kr.github.io/robot-evidence/#exchange) · [Joint state explorer](https://eager-kr.github.io/robot-evidence/#joint) · [Experiments](https://eager-kr.github.io/robot-evidence/#study1) · [Unitree H2](https://eager-kr.github.io/robot-evidence/#pilot)

A supervisor wants to inspect a production line. A gauge sends the receiving computer three reports about high pressure. Two reports describe the same measurement. How can the computer determine whether the supervisor has enough evidence and permission to ask the equipment controller for an inspection?

EAGER runs on the receiving computer. It identifies which observations the reports describe, checks whether they agree and consults the supervisor’s local permissions. The controller may still refuse the request. EAGER itself never operates the equipment.

**[Try the playground](https://eager-kr.github.io/robot-evidence/guide.html)** · [Ten Python tutorials](https://eager-kr.github.io/robot-evidence/learn.html) · [Notebook](eager-kr/docs/course.ipynb) · [Input and output reference](eager-kr/docs/STUDIO.md)

**[Try the telescope review](https://eager-kr.github.io/robot-evidence/guide.html#telescope)** · [Run the acceptance notebook](eager-kr/examples/observatory.ipynb). Three exposures yield four reports. Predict the effect of a duplicate, a revoked grant and a contrary observation.

## Start here

Suppose two distinct high pressure readings are required for an inspection. A report about the same sample arrives twice. Follow the two paths into A, then add B in the playground.

```mermaid
flowchart TD
  R1["Report r1 · 87 kPa"] --> A["Sample A"]
  R2["Report r2 · 87 kPa"] --> A
  R3["Report r3 · 91 kPa"] --> B["Sample B"]
  A --> V["Both exceed 80 kPa"]
  B --> V
  V --> C["Candidate · inspect"]
  C --> D["Review request"]
  G["Local grant for inspection"] --> D
  F["Current readings"] --> D
  D --> P["Controller pending"]
```

Use a new directory, Git and Python 3.10 or later. The example writes three files into the working directory, replacing existing files with the same names.

```bash
git clone https://github.com/EAGER-KR/robot-evidence.git
cd robot-evidence
python -m pip install ./eager-kr
mkdir practice
cd practice
python ../eager-kr/examples/inspect_line.py
```

The gauge first measures 87 kPa and sends a report about measurement A. Its second report describes A again. EAGER returns `hold` both times because the facility requires two different measurements above 80 kPa. The gauge then measures 91 kPa and reports measurement B. The receiving computer checks the supervisor’s permission and returns `review`. The controller may now consider the request.

- Open **review.svg** in your browser. The arrows show why reports r1 and r2 both refer to measurement A.
- Open **evidence.json** in a text editor. Compare the report names with the measurement names. This is the information a second station can receive.
- Choose **Import JSON** in the [playground](https://eager-kr.github.io/robot-evidence/guide.html) and load **private.json**. The browser checks whether it can reproduce the decision using the recorded local permissions. Keep this file private.

| I want to | Start here |
|---|---|
| Learn the API or adapt it to a new application | [First review](eager-kr/README.md#first-review) · [Interactive guide](https://eager-kr.github.io/robot-evidence/guide.html) |
| Diagnose a hold or configure a new procedure | [Troubleshooting](eager-kr/README.md#troubleshooting) · [Advanced API](eager-kr/docs/API.md) |
| Exchange records across agents | [Graph exchange](eager-kr/docs/EXCHANGE.md) |
| Reproduce the studies | [Replication map](#reproduction-map) · [Validation scope](eager-kr/docs/VALIDATION.md) |
| Identify the evaluated code, current version and reuse terms | [Release record](RELEASES.md) · [Citation](CITATION.cff) |

Run `cd ..` to return to the repository root before following the research instructions below.

## Research problem

A robot acts under assumptions about its surroundings. When one fails, the robot must determine whether a recovery applies and whether it may invoke it. A planner, monitor and controller can each hold a different view of the same execution.

Knowledge graphs can express procedures and observations. Provenance records identify sources. Agent interfaces deliver information, and local policies restrict actions. These capabilities leave an information requirement unresolved. **Which distinctions must survive translation and exchange for the receiver to recover the same action decisions as it could from the full history?**

The distinction matters twice. Two executions can look identical to a receiver even though only one qualifies for review. Conversely, two executions can agree on all available actions today and diverge after the same evidence arrives. The second problem persists even if every present decision was preserved.

## Framework

1. **Represent the request.** Each attempt uses a procedure version and tests an assumption. A procedure identifies the planned operation and its fallback. An edit can change the proposed tool without granting permission to use it.
2. **Validate before counting.** The receiver checks authenticated report fields, scope, issuer and model permission. It then forms sets of acquisition IDs supporting or violating the assumption. A repeated delivery adds no ID. An uncertain reading adds neither sign. Definite evidence on both sides blocks both branches.
3. **Separate review and clearance.** A branch must satisfy corroboration, the procedure relation and local authority. The controller retains a separate veto. A correct review decision does not establish physical safety.

[Definitions, assumptions and derivations](ANALYSIS.md) cover decision equivalence, finite-population errors, overlapping additions and retractions.

## What the results establish

| Question | Result under the stated assumptions |
|---|---|
| How much state preserves alignment and the full motion choice? | With three IDs and threshold two, alignment alone needs 10 states, joint selection 18 and both together 26. The public verifier checks 50,462,976 history–addition pairs. |
| Does exchange preserve decisions? | All six directed translations matched centralized review on the same 369,024 decisions per direction. The reference sees the reports actually delivered. |
| Can current agreement conceal information loss? | Keeping only the last report per acquisition changed the state on 19,864 of 123,008 deliveries. In 588, current decisions agreed but a common addition separated them. |
| How much state preserves both branches? | Four special states and each nonempty single-sign set below its own threshold. With four IDs and both thresholds at two the minimum is 12 states, requiring four bits for an index. |
| Can a controller repair missing context? | In 14,336 assignments, default substitution gave 768 false reviews. The independently varied controller bit left 384 incorrect clearances. |
| Which missing fields force errors? | With report IDs alone, exact redelivery retains all 128 eligible inputs at zero false admissions. Fresh assertions retain 98, as does hiding both IDs. With attempt, procedure version or issuer permission removed individually, it retains none. |
| When do counts fail? | At threshold four, summing local counts falsely admitted 395 of 4,096 pairs. Taking the maximum missed 1,070. The exact merge agreed with union on every pair. |
| Does completion imply admissibility? | On duplicate evidence, counting reports completed 180 insertions while selecting all 180 motions prematurely. The reference obtained corroboration before selecting the same successful responses. |

These are exact counts on specified finite populations and comparisons on stored simulated trajectories. They are not estimates of deployment error rates.

## Reproduction map

For the JavaScript checks below, start at the repository root with Node.js 18 or newer. No packages, API keys or network calls are needed to run the enumerations. To explore offline, keep the scripts and stylesheet beside [index.html](index.html) and open it in a browser. The optional robot photograph is loaded from Unitree.

```bash
node control.js
node enumeration.js
node sensitivity.js
node joint.js
node verify.cjs
```

| Paper result | Reproduction and interpretation |
|---|---|
| Figure 1 and reader Table 7 | [Framework](https://eager-kr.github.io/robot-evidence/#control) and [formats](https://eager-kr.github.io/robot-evidence/#views). Conceptual mappings, not tests of deployed protocols. |
| Figures 2–4 | Insertion schematic, [graph views](https://eager-kr.github.io/robot-evidence/#views) and [evidence lab](https://eager-kr.github.io/robot-evidence/#lab) in index.html. |
| Figures 5–6 and the single-branch bound | [History comparisons](https://eager-kr.github.io/robot-evidence/#preservation) and [verify.cjs](verify.cjs) compare future-answer vectors with exact summary states for all thresholds 1–6 on six IDs. |
| Two-branch bound | [joint.js](joint.js) enumerates both signs, all 16 threshold pairs and all 256 × 256 history–addition pairs per setting. [Run it in the browser](https://eager-kr.github.io/robot-evidence/#joint). |
| Table 2 · reader 2 · Study 1 | [control.js](control.js) enumerates 14,336 assignments. Default substitution gives 768 false reviews and 384 incorrect clearances. |
| Table 3 · reader 3, 11–12, 14 · Study 2 | [enumeration.js](enumeration.js) groups 21,952 assignments. M minimizes total errors. W minimizes missed eligible cases at zero false admissions. |
| Table 4 · reader 4, 13 · Study 3 | [sensitivity.js](sensitivity.js) enumerates 16 copy settings and 4,096 ordered subset pairs per merge threshold. [verify.cjs](verify.cjs) independently evaluates Appendix D’s multiplicity recurrence and closed-form overlap counts. |
| Combined queries | [State-count derivation](ANALYSIS.md#alignment-and-joint-selection) and [exhaustive CPU check](eager-kr/validation/theory.py). Use the [validation instructions](eager-kr/docs/VALIDATION.md#public-checks). |
| Table 1 · reader 1, 18–19 · Study 4 | [Exchange explorer](https://eager-kr.github.io/robot-evidence/#exchange), [worked example](eager-kr/examples/hidden_loss.py) and [aggregate results](ANALYSIS.md#distributed-graph-exchange). [Generate the synthetic grid](eager-kr/docs/VALIDATION.md#synthetic-graph-exchange) without private archives. [Download the 576 aggregate rows](study4.csv) shared across routes. Original timing and archived H2 replay remain separate. |
| Reader Appendix G | [Python implementation](eager-kr/), [tested examples](eager-kr/examples/) and [validation scope](eager-kr/docs/VALIDATION.md). |
| Tables 5–6 · reader 5–6, 15–17 · H2 | [Intervention explorer](https://eager-kr.github.io/robot-evidence/#pilot). The 16 motion summaries and 36 replay cells in [pilot.js](pilot.js) are public aggregates. Run `node pilot.js` to emit JSON. |
| Reader Appendix D · slot alphabet | [enumeration.js](enumeration.js) defines seven slot states, copy flags and local checks. Empty-slot masks remain distinct assignments. |
| Reader Appendix E · policy, controller and contact tables | The replay uses six policies on six report conditions. See [scoring and paired inference](ANALYSIS.md#simulation-and-replay). [Matrix](https://eager-kr.github.io/robot-evidence/#matrix) and [refresh sensitivity](https://eager-kr.github.io/robot-evidence/#refresh) display the aggregate findings. |

For the public Python checks, run these commands from the repository root in a fresh Python 3.12 environment. The output filename must be unused.

```bash
cd eager-kr
python -m pip install '.[validation]'
python -m unittest discover -s tests -v
python validation/theory.py
python validation/study4.py --csv study4.csv
```

With Python dependencies installed and Node on the search path, `bash validation/check.sh` runs the full public suite from `eager-kr/`. The verifier exits with an error on mismatch. Study 1 and 2 include numerical regression checks. The general formulas for Study 3 are evaluated separately from exhaustive enumeration. Finite checks cover the enumerated domains. The public repository does not include the private simulation code or row-level archive.

## Scope and failure boundaries

The receiver trusts its local policy, authentic bindings and stable acquisition identifiers. A malicious or faulty source can suppress a report, and multiple observations may share a calibration error. The framework characterizes decisions on the available validated record. It does not establish authentication, cross-receiver agreement or sensor accuracy. Retractions and policy changes can require the original assertions. See [counterexamples](ANALYSIS.md#when-the-assumptions-change).

## Unitree H2 simulation

The pilot panel displays aggregate MuJoCo 3.3.7 results. Its schematic illustrates the response and does not replay recorded joint motion. Thirty matched seeds × three lateral offsets × two loads × four responses give 720 trajectories. Success requires 10–17 mm depth and at most 2 mm radial error at every sample in the final 100 ms.

| Disturbance | Insert only | Realign | Brace | Both |
|---|---:|---:|---:|---:|
| Neither | 30/30 | 30/30 | 30/30 | 30/30 |
| Lateral | 0/60 | 60/60 | 0/60 | 60/60 |
| Axial | 0/30 | 0/30 | 30/30 | 30/30 |
| Both | 0/60 | 0/60 | 0/60 | 60/60 |

Six rules × six report conditions × 180 matched states yield 6,480 offline selections or holds. Select **Duplicate observation** to see how 180 successful insertions can conceal 180 premature decisions. Select **Stale attempt** to compare 30/180 successes without attempt binding with 180/180 after a guaranteed refresh.

The fixed-base model uses three shoulder joints and wrist tools. The selector receives advance load notice. Reports share a simulated estimate. No hardware validation, latency measurement or independent sensing is implied. The public repository contains aggregate results and the interactive viewer. It excludes private simulation files.

### Operation substitution

The always-both comparator replaces the evidence-selected operation before checking the replacement against local permissions and the controller. For current evidence the selected operation differs from the combination in 30 + 60 + 30 = 120 states. The same count applies after a successful refresh of stale or duplicated reports. These substitutions explain why zero premature selections cannot establish that the executed command matched the evidence. The archived premature metric is unchanged.

### Refresh sensitivity

Conditional on the same stationary state and correct replacements, d timely pairs give d completions and 180 − d holds. Waiting beats the stale baseline at 31 timely pairs. In the duplicate condition it can only tie the 180 completions from counting copies. Every premature selection is avoided by waiting or holding. This is an analytical comparison with no new trials.

## Independent checks on the three enumerations

Count assignments before projecting reports. Both values of a copy flag on an empty slot yield the same message but remain distinct assignments.

**Study 1.** This task requires an exact match to a specific trusted record, including the designated acquisition. Each of six mismatches is hidden in 32 of 64 visibility patterns. With all three review checks passing, two controller settings and two branches give 6 × 32 × 2 × 2 = 768 false reviews under default filling. Requiring every field retains one pattern per branch and controller setting, missing 256 − 4 = 252 eligible reviews.

**Study 2.** When both identifiers are hidden, the direct rule falsely admits one qualifying violation copied once. Each remaining slot permits five states and two copy settings after excluding admissible support and violation. There are three choices of violation slot, giving 3 × 10² = 300 false admissions. Two uncopied violations leave one slot with ten settings, giving 3 × 10 = 30 eligible assignments indistinguishable from ineligible ones. Ignoring contrary support admits two violations and one support in 3 × 8 = 24 assignments.

**Study 3.** A union of size i gives C(6,i) × 3ⁱ ordered pairs because every included observation can belong to the first robot, the second or both. Summing for i below four gives 694 ineligible pairs. Each robot has 42 subsets below threshold, so taking the maximum misses 42² − 694 = 1,070 eligible pairs. Of twelve possible memberships, fewer than four are occupied in 1 + 12 + 66 + 220 = 299 pairs. All have union size below four. Adding counts falsely admits the other 694 − 299 = 395 ineligible pairs.
