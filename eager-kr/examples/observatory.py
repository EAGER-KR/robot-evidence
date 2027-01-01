"""Synthetic observatory focus review. No hardware calls."""
# Run this in an empty working directory. Existing output files will be replaced.
from eager_kr import Scenario, Procedure, Rule, ObservationGraph, Inspection
import json
from pathlib import Path
from xml.etree import ElementTree

predictions = [
    "hold", "hold", "hold", "hold", "review",
    "veto", "clear", "hold", "hold", "hold",
]
rule = Rule("star_width", "px", "<=", 2.5)
p = Procedure("night-9", "focus-v1", "sharp", "expose", "refocus", "width-v1", rule)
assert [rule.interpret(x, "px") for x in (2.49, 2.5, 2.51)] == ["support","support","violate"]
def desk():
    return Scenario(p, sources=["guide", "archive"], proposer="astronomer", minimum=3)

j = desk()
j.grant("refocus")
j.measure("q1", "img-1", "guide", 2.5, "px")
j.measure("q2", "img-1", "archive", 2.5, "px")
j.measure("q3", "img-2", "guide", 2.4, "px")
j.measure("q4", "img-3", "guide", 2.1, "px")
assert "acquisition/img-1" in j.graph.nodes()
assert ("delivery/2", "cites", "acquisition/img-1") in j.graph.edges()
j.graph.render("inputs.svg")
flow = list(j.history("expose", current=True)[1:])
assert [len(d.support) for d in flow] == [1,1,2,3]
assert flow[1].steps[-1] == "same acquisition"
assert flow[-1].permission == "missing"
assert j.review("refocus", current=True).permission == "inapplicable"
j.grant("expose")
for answer in (None,False,True):
    flow.append(j.review("expose", current=True, controller=answer))
saved = flow[4]
saved.save("night.json")
saved.graph.export("star-inputs.json")
saved.render("night.svg")
assert set(json.loads(Path("star-inputs.json").read_text())) == {"format","procedure","rows"}
assert not j.review("expose",current=False,controller=True).decision.cleared
j.revoke("expose")
flow.append(j.review("expose",current=True,controller=True))
assert Inspection.replay("night.json")==saved
k=desk()
k.receive(ObservationGraph.load("star-inputs.json"))
assert not k.authorizations
flow.append(k.review("expose", current=True))
k.grant("expose")
k.measure("q5", "img-4", "guide", 2.6, "px")
final=k.review("expose",current=True,controller=True)
flow.append(final)
assert final.support==("img-1","img-2","img-3") and final.violate==("img-4",)
assert final.controller=="not reached" and final.permission=="unchecked"
final.save("disagreement.json")
final.render("disagreement.svg")
for name in ("inputs.svg","night.svg","disagreement.svg"):
    ElementTree.parse(name)
for d in flow:
    print(d.status, len(d.support),len(d.violate),d.permission,d.controller)
assert [d.status for d in flow]==predictions
print("All ten predictions matched. Replay and graph checks passed.")
