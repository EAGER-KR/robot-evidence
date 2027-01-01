# EAGER: Evidence and Authority Graphs for Execution Review in Physical AI

**Evidence and Authority Graphs for Execution Review** · Python 3.10+ · Research prototype 0.1.1

EAGER lets a receiver check whether the evidence for a proposed operation satisfies a procedure and whether the receiver has authorized it. A second report can refer to the same acquisition as the first. Counting reports would then give the appearance of corroboration. EAGER tracks both identities, preserves disagreements and checks grants locally each time the caller requests review.

The distribution is `eager-kr`. Import `eager_kr`. This implementation is separate from the existing `eager` PyPI package and the [EAGER reinforcement learning project](https://github.com/flowersteam/EAGER). Install from this repository. The package has not been published to PyPI.

## Install from this directory

```bash
python -m pip install .             # core, no runtime dependencies
python -m pip install '.[exchange]' # optional RDF and GraphML support
python -m unittest discover -s tests -v
```

Run the examples from `eager-kr/` after installation. Only the third requires the exchange extra.

```bash
python examples/review.py
python examples/hidden_loss.py
python examples/exchange.py
```

## Review a recovery request

```python
from eager_kr import (Authority, Binding, EvidenceGraph, Receiver, Report,
                      ReviewPolicy, Scope)

scope = Scope("R17", "V1", "fixed")
brace = Binding("V1", "fixed", "violate", "brace1")
grants = Authority(proposers={"planner"})
grants.grant(brace)
robot = Receiver(ReviewPolicy(2), permit={("inspector", "M1")},
                 bindings={brace}, authority=grants)
first = Report("h1", "cam:17", "inspector", *scope, "M1", "violate")
robot.merge(EvidenceGraph([first, first._replace(h="h2")]))
request = dict(scope=scope, proposer="planner", operation="brace1", current=True)
assert robot.review(**request).status == "hold"       # one acquisition
robot.merge(EvidenceGraph([first._replace(h="h3", e="cam:18")]))
assert robot.review(**request).status == "review"     # two acquisitions
assert robot.review(**request, controller=False).status == "veto"
before = robot.review(**request, controller=True)
grants.revoke(brace)
result = robot.review(**request, controller=True)
assert result.status == "hold"
assert before.context.grant_present and not result.context.grant_present
print(result.explanation, result.supporting_evidence)
```

The controller input records an external check. EAGER never commands a motor. A successful review concerns the reports delivered to this receiver. A later report can overturn it. Recheck the current snapshot, authority and controller at the point of use.

## Learn and reproduce

| Question | Guide | Run |
| --- | --- | --- |
| Which prior observations count? | [Policy and API](docs/API.md) | `python examples/review.py` |
| Why save a conflict that currently changes nothing? | [Merging and exchange](docs/EXCHANGE.md) | `python examples/hidden_loss.py` |
| How do I translate between agents? | [Wire profiles](docs/EXCHANGE.md#exchange-profiles) | `python examples/exchange.py` |
| Which results were reproduced? | [Validation record](docs/VALIDATION.md) | `python validation/theory.py` with `.[validation]` for the public checks |

The paper evaluated [0.1.0](https://github.com/kauroy1994/robot-evidence/tree/6cf0a01bff9dd2619b3dd572764348cd4b248d7c/eager-kr). The 0.1.1 source adds immutable review context, explicit input checks and a [synthetic Study 4 verifier](validation/study4.py). The scalar and joint implementation uses a common threshold. The H2 graph profile assumes fixed procedure bindings, and the private H2 replay requires archived inputs. The examples and unit tests use synthetic inputs. No inference endpoint, network service, GPU, simulator or robot is required to run the library. Install dependencies before running offline.

## Scope

This prototype assumes authenticated fields, stable names for acquisitions, and a shared interpretation of procedures. It cannot detect missing reports, measure sensor independence, enforce physical safety or resolve semantic differences between ontologies. Use the exchange adapters only with trusted data in the documented profile. Research use requires independent validation for any new procedure or physical setting.
