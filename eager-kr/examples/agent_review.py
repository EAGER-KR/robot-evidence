from eager_kr import Procedure, Rule, Scenario


def propose_action():
    # Stand-in for the action selected by your existing agent.
    return "inspect"


def controller_allows(action):
    # Simulate a controller that refuses the inspection.
    print("Controller received:", action)
    return False


def process_request(job, action, current):
    result = job.review(action, current=current)
    print("EAGER returned:", result.status)
    if result.status == "review":
        reply = controller_allows(action)
        result = job.review(action, current=current, controller=reply)
    return result


procedure = Procedure(
    attempt="run_2", version="v1", assumption="pressure_ok",
    operation="resume", recovery="inspect", model="limit_check",
    rule=Rule(metric="pressure", unit="kPa", operator="<=", limit=80),
)
job = Scenario(procedure, sources=["gauge"], proposer="planner", minimum=2)
job.grant("inspect")

# These two dictionaries stand in for messages received by your application.
readings = [
    {"report": "r1", "acquisition": "A", "source": "gauge", "value": 87, "unit": "kPa"},
    {"report": "r2", "acquisition": "B", "source": "gauge", "value": 91, "unit": "kPa"},
]
for reading in readings:
    job.measure(**reading)

action = propose_action()
print("Agent proposed:", action)
decision = process_request(job, action, current=True)
print("Final status:", decision.status)
