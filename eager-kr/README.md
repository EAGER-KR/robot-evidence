# EAGER for Python · 0.3.0

A supervisor wants to inspect a production line. A gauge sends the receiving computer three reports about high pressure. Two reports describe the same measurement. How can the computer determine whether the supervisor has enough evidence and permission to ask the equipment controller for an inspection?

EAGER runs on the receiving computer. It identifies which observations the reports describe, checks whether they agree and consults the supervisor’s local permissions. The controller may still refuse the request. EAGER itself never operates the equipment.

**[Try the playground](https://eager-kr.github.io/robot-evidence/guide.html)** · [Ten Python tutorials](https://eager-kr.github.io/robot-evidence/learn.html) · [Notebook](docs/course.ipynb) · [Input and output reference](docs/STUDIO.md)

[New application walkthrough](examples/observatory.ipynb) · [Telescope playground](https://eager-kr.github.io/robot-evidence/guide.html#telescope) · [Executable checks](examples/observatory.py)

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

## First review

Here is the example without file writes. Change a measurement, the rule or the grant and compare the trace with your prediction.

```python
from eager_kr import Procedure, Rule, Scenario

rule = Rule("pressure", "kPa", "<=", 80)
procedure = Procedure(
    attempt="run-7", version="v1", assumption="pressure_ok",
    operation="resume", recovery="inspect", model="pressure-v1",
    rule=rule,
)
job = Scenario(procedure, sources=["gauge"], proposer="supervisor", minimum=2)

print(job.grant("inspect"))
for report, acquisition, value in [("r1", "A", 87), ("r2", "A", 87), ("r3", "B", 91)]:
    job.measure(report, acquisition, "gauge", value, "kPa")
    result = job.review("inspect", current=True)
    print(result.explain_reports()[-1])
    print("EAGER returned", result.status)
print(result.explain())
assert result.status == "review"
```

| Report | Acquisition | Contribution | Decision |
|---|---|---|---|
| r1 | A | counted | hold |
| r2 | A | same acquisition | hold |
| r3 | B | counted | review |

## Adapt the example

Start with the [application checklist and field contracts](docs/STUDIO.md). Use `job.graph.nodes()` and `job.graph.edges()` to inspect the graph, `job.authorizations` for local permissions and `result.support`, `result.violate` and `result.steps` for the evidence. Run `job.history("inspect", current=True)` for every prefix under the same settings. Supply a real freshness check and controller result when integrating with an external system.

[Seal inspection](https://eager-kr.github.io/robot-evidence/learn.html#lesson-6) · [Cold chain](https://eager-kr.github.io/robot-evidence/learn.html#lesson-4) · [Joint robot motion](https://eager-kr.github.io/robot-evidence/learn.html#lesson-7) · [Warehouse exchange](https://eager-kr.github.io/robot-evidence/learn.html#lesson-8)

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
