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
