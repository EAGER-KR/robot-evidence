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
result.graph.export("evidence.json")
result.save("private.json")
result.render("review.svg")
