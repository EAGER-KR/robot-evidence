# EAGER for Python

Decide whether the evidence for a proposed operation is sufficient to refer it to a controller. EAGER records the reasons for a hold and the permissions checked. It never actuates equipment.

[First review](#first-review) · [Adapt the example](#adapt-the-example) · [Troubleshooting](#troubleshooting) · [API](docs/API.md) · [Multiple agents](docs/EXCHANGE.md) · [Research](docs/VALIDATION.md)

## Start here

Use Python 3.10 or later. With Git installed, run these commands in a terminal. Skip the first two commands if you are in the repository's `eager-kr` directory. The package is installed from source. The core requires no extra dependencies.

```bash
git clone https://github.com/EAGER-KR/robot-evidence.git
cd robot-evidence/eager-kr
python -m pip install .
python examples/start.py
```

## First review

A supervisor may request inspection when two distinct measurements indicate that pressure exceeds a limit. One gauge reading arrives twice under different report IDs. A new reading then confirms the violation. In the same environment, save the following as `first_review.py` and run `python first_review.py`.

```python
from eager_kr import Eager

job = Eager(
    attempt="run-7", version="v1", assumption="pressure within limit",
    operation="resume", recovery="inspect", reporter="gauge",
    model="pressure-v1", proposer="supervisor", min_observations=2,
)
job.authorize("inspect")


def show():
    result = job.evaluate("inspect", current=True)
    print(result.status, len(result.supporting_evidence), result.explanation)


job.observe(report_id="r1", observation_id="sample-1", verdict="violate")
show()
job.observe(report_id="r2", observation_id="sample-1", verdict="violate")
show()
job.observe(report_id="r3", observation_id="sample-2", verdict="violate")
show()
```

Expected output from both scripts

```text
hold 1 insufficient distinct acquisitions
hold 1 insufficient distinct acquisitions
review 2 review
```

The number is the count of distinct supporting observations. The second report describes sample 1 again, so the count stays at one. The third report describes sample 2. The request now qualifies for a controller check. No equipment has been instructed to move.

## Adapt the example

1. **Name the procedure.** Set `attempt` to the current run, `version` to the procedure revision and `assumption` to the condition being assessed. Create a fresh instance for a new run.
2. **Choose both actions.** A `support` verdict favors the planned `operation`. A `violate` verdict favors the `recovery`. An `unknown` verdict provides no vote. The high-level interface sets both tool names for you.
3. **Identify the source.** Set `reporter` and `model` to the trusted source and assessment method. You must authenticate incoming data and check its scope before using this single-source interface. EAGER takes verdicts as input. It does not interpret raw measurements.
4. **Decide who may propose an action.** Set `proposer` and authorize each permitted action explicitly. No action is approved initially. A grant is local to this instance. Use `job.revoke("inspect")` to withdraw it.
5. **Preserve identity.** Use a unique report ID for each assertion. Repeat the observation ID whenever reports describe the same measurement. Different readings can agree. A duplicate never counts twice. Conflicting uses of one report ID invalidate that identifier.
6. **Read the result.** Supply `current=True` only after confirming that readings remain current. Inspect `status`, `reasons`, `supporting_evidence`, `rejected_reports` and `context`. Evaluate again whenever records, grants or controller results change.

| Status | What to do next |
|---|---|
| `hold` | Inspect the reasons. More observations can address missing corroboration. A surviving contrary verdict blocks both branches. |
| `review` | Request a separate controller decision for the exact proposed operation. |
| `veto` | The controller declined the proposed operation. |
| `clear` | The supplied checks passed for this snapshot. Recheck before use. |

For the example above, `job.evaluate("inspect", current=True, controller=False)` records a veto. Pass the external controller's actual result, never a constant chosen to force clearance.

### Industrial inspection

This second example evaluates a planned operation. An opposing reading subsequently withdraws eligibility.

```python
from eager_kr import Eager

line = Eager(attempt="lot-8", version="v3", assumption="seal intact",
             operation="pack", recovery="reinspect", reporter="camera",
             model="seal-v2", proposer="line lead")
line.authorize("pack")
line.observe(report_id="r1", observation_id="frame-A", verdict="support")
line.observe(report_id="r2", observation_id="frame-B", verdict="support")
assert line.evaluate("pack", current=True).status == "review"
line.observe(report_id="r3", observation_id="frame-C", verdict="violate")
assert "conflicting evidence" in line.evaluate("pack", current=True).reasons
```

## Troubleshooting

| Problem | Check |
|---|---|
| Import fails | Install with the same interpreter used to run the script. The import is `eager_kr`, the directory is `eager-kr`. |
| Count stays at one | Inspect observation IDs and rejected reports. Never assign a fresh observation ID to a copy. |
| Missing local authority | Check that the requested operation has a local grant for this procedure. |
| Unbound operation | Check the verdict and the requested action. Support selects the planned action, violation selects recovery. |
| Unexpected conflict | Check both signs and the scope. Do not discard inconvenient reports. |
| Tool mismatch in the advanced API | Set `EvidenceGraph(..., tools=(planned, fallback))` consistently on every graph. |

## Beyond one source

Use the [advanced receiver](docs/API.md) for multiple issuers, reports spanning attempts, disputed IDs across scopes or joint choices. The single-source interface assigns its configured metadata to every observation. Never use it to relabel unverified peer data.

| Goal | Run from this directory |
|---|---|
| Review, revoke and inspect a grant | `python examples/review.py` |
| See two holds diverge after one update | `python examples/hidden_loss.py` |
| Exchange reports between agents | `python -m pip install '.[exchange]'` then `python examples/exchange.py` |
| Run the tests | `python -m unittest discover -s tests -v` |
| Reproduce the synthetic studies | [Validation instructions and archive limits](docs/VALIDATION.md) |

The paper evaluated [0.1.0](https://github.com/EAGER-KR/robot-evidence/tree/6cf0a01bff9dd2619b3dd572764348cd4b248d7c/eager-kr). Version 0.1.1 added review context and synthetic exchange verification. Version 0.2.0 adds the `Eager` interface while retaining `Receiver` and the original decision semantics. See the [release record](../RELEASES.md).
