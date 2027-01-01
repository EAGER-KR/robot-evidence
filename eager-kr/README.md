# EAGER for Python · 0.3.0

EAGER reviews a requested operation using evidence and local permission. You supply a condition, reports, the permitted sources and the proposed action. You receive a graph, a delivery-by-delivery explanation and a decision. No device is controlled.

**[Try the playground](https://eager-kr.github.io/robot-evidence/guide.html)** · [Ten Python tutorials](https://eager-kr.github.io/robot-evidence/learn.html) · [Notebook](docs/course.ipynb) · [Input and output reference](docs/STUDIO.md)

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

Expect two holds and then review. Sample A counts once. Sample B brings the total to two. Open **review.svg** to inspect the paths, **evidence.json** for the graph and **private.json** for the full local record. Import private.json into the [playground](https://eager-kr.github.io/robot-evidence/guide.html) to verify the result. Keep private records local.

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
    print(report, result.steps[-1], result.violate, result.status)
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
