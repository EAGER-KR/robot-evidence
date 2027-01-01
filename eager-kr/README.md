# EAGER for Python · 0.3.0

EAGER is a Python library that checks whether a proposed operation has enough evidence and the required local permission to go to a controller. Your script supplies the observations, permission and requested action. EAGER returns a decision. It never operates equipment.

**[Getting started with EAGER](https://eager-kr.github.io/robot-evidence/guide.html)** · [Using an existing agent](https://eager-kr.github.io/robot-evidence/agent.html) · [API reference](docs/STUDIO.md)

## Start here

You need Python 3.10 or later and Git. The example runs in one Python process with no agent, server, hardware or API key. Open a terminal and run

```bash
git clone https://github.com/EAGER-KR/robot-evidence.git
cd robot-evidence
python -m pip install ./eager-kr
python eager-kr/examples/first_review.py
```

## First review

A supervisor is permitted to request an inspection when two separate pressure measurements exceed 80 kPa and no measurement contradicts them. The [example script](examples/first_review.py) supplies the readings directly. The gauge and supervisor are names in the data. The script never connects to a device.

| What your program supplies | What EAGER returns | What your program can do |
|---|---|---|
| Report r1 about measurement A, 87 kPa | `hold` | Wait for a second measurement. |
| Report r2 about the same A | `hold` | Keep waiting. A copy adds no evidence. |
| Report r3 about measurement B, 91 kPa | `review` | Ask the controller to consider the inspection. |

The call `result = job.review("inspect", current=True)` returns an `Inspection` object. Read `result.status` to decide what to do next. The example assumes the readings are fresh. Your own application must check that assumption. The controller response remains pending until you supply it.

<details>
<summary>Complete Python example</summary>

```python
from eager_kr import Procedure, Rule, Scenario

# 1. State the condition that your readings will be tested against.
rule = Rule(metric="pressure", unit="kPa", operator="<=", limit=80)
procedure = Procedure(
    attempt="run_1", version="v1", assumption="pressure_ok",
    operation="resume", recovery="inspect", model="limit_check", rule=rule,
)
print(rule.metric, rule.operator, rule.limit, rule.unit)

# 2. Supply your application's permission and evidence requirements.
job = Scenario(procedure, sources=["gauge"], proposer="supervisor", minimum=2)
permission = job.grant("inspect")
print("Requester:", permission.proposer)
print("Permitted request:", permission.operation)
print("Measurements required:", job.minimum)

# 3. Submit the first measurement and check the inspection request.
reading = job.measure(report="r1", acquisition="A", source="gauge", value=87, unit="kPa")
print("Assessment:", reading.verdict)
result = job.review("inspect", current=True)
print("Above limit:", result.violate)
print("Decision:", result.status)

# 4. Report the same measurement again under a different message ID.
job.measure(report="r2", acquisition="A", source="gauge", value=87, unit="kPa")
result = job.review("inspect", current=True)
print("Reason:", result.steps[-1])
print("Above limit:", result.violate)
print("Decision:", result.status)

# 5. Supply a second measurement and use the returned decision.
job.measure(report="r3", acquisition="B", source="gauge", value=91, unit="kPa")
result = job.review("inspect", current=True)
print("Above limit:", result.violate)
print("Decision:", result.status)
print("Permission:", result.permission)
print("Controller:", result.controller)
if result.status == "review":
    print("Ready to ask the controller.")
```

</details>

## Adapt the example

Replace the numeric readings and their IDs in `job.measure()`. Keep the same acquisition ID when two reports describe the same measurement. Define the rule and both operations for your own procedure. Only record grants from your application's trusted policy. See the [input contract](docs/STUDIO.md) and [optional notebook examples](docs/course.ipynb).

## Troubleshooting

| Symptom | First check |
|---|---|
| Import fails | Use the same Python interpreter for installation and execution. Check `eager_kr.__version__`. |
| Count stays at one | Inspect `result.steps`. A copy retains the original acquisition ID. |
| Inapplicable permission | Compare `result.candidate` with `result.request.operation` and the sign on the grant. |
| Missing permission | Verify that the local proposer has the applicable versioned grant. |
| Conflicting evidence | Inspect both sign sets. Do not discard contrary reports. |
| Disputed report | Check every payload for the same report ID. |
| Unexpected hold | Inspect `result.explain()`, `result.decision.rejected_reports` and `result.request.current`. |

## Additional interfaces

The [Receiver API](docs/API.md) supports multiple models, cross-scope disputes and joint queries. The earlier single-source `Eager` interface and `examples/start.py` remain available. Use `Scenario` for the graph inspector. For the following commands, change to the repository's `eager-kr` directory.

| Goal | Run from this directory |
|---|---|
| Review, revoke and inspect a grant | `python examples/review.py` |
| See two holds diverge after one update | `python examples/hidden_loss.py` |
| Exchange reports between agents | `python -m pip install '.[exchange]'` then `python examples/exchange.py` |
| Run the tests | `python -m unittest discover -s tests -v` |
| Reproduce the synthetic studies | [Validation instructions and archive limits](docs/VALIDATION.md) |

The paper evaluated [0.1.0](https://github.com/EAGER-KR/robot-evidence/tree/6cf0a01bff9dd2619b3dd572764348cd4b248d7c/eager-kr). Version 0.1.1 added review context and synthetic exchange verification. Version 0.2.0 adds the `Eager` interface while retaining `Receiver` and the original decision semantics. See the [release record](../RELEASES.md).
