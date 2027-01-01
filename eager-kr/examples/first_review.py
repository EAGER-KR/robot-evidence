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
