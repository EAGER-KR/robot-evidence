"""Rebuild the static course and notebooks from runnable, self-checking lessons."""
from contextlib import redirect_stdout
from html import escape
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import os

ROOT = Path(__file__).resolve().parents[2]
repo = "https://github.com/EAGER-KR/robot-evidence"
lessons = []


def lesson(title, intro, code, outcome, exercise, solution):
    lessons.append((title, intro, code.strip()+"\n", outcome, exercise, solution.strip()+"\n"))


pressure = '''from eager_kr import Procedure, Rule, Scenario

rule = Rule("pressure", "kPa", "<=", 80)
procedure = Procedure(
    attempt="run-7", version="v1", assumption="pressure_ok",
    operation="resume", recovery="inspect", model="pressure-v1",
    rule=rule,
)
job = Scenario(procedure, sources=["gauge"], proposer="supervisor", minimum=2)
'''

seal = '''from eager_kr import Procedure, Rule, Scenario

p = Procedure("lot-8", "v1", "seal_intact", "release", "reinspect",
              "defect_score-v1", Rule("defect_score", "ratio", "<=", 0.05))
job = Scenario(p, sources=["camera"], proposer="supervisor")
job.measure("r1", "A", "camera", 0.03, "ratio")
job.measure("r2", "A", "camera", 0.03, "ratio")
job.measure("r3", "B", "camera", 0.02, "ratio")
'''

lesson("Read the evidence",
       "A pressure gauge sends measurements to a computer that runs EAGER. A supervisor asks the computer to refer an inspection request to the controller. The assumption is that pressure is at most 80 kPa. An acquisition is one sampling event. A report is an assertion about it. Predict whether one reading of 87 kPa suffices when two distinct acquisitions are required.",
       pressure+'''
row = job.measure("r1", "A", "gauge", 87, "kPa")
result = job.review("inspect", current=True)
print(row)
print(result.explain())
assert result.status == "hold" and result.violate == ("A",)
''',
       "The comparison produces a violation. The review stops at corroboration. An unchecked permission conveys no information about whether a grant exists.",
       "Will a grant by itself release the hold?",
       '''job.grant("inspect")
assert job.review("inspect", current=True).status == "hold"
print("Still held. Only A was observed.")''')

lesson("Build a first application",
       "Create a fresh Python file. The receiver has permission to refer the supervisor’s inspection request when two readings exceed 80 kPa and no reading contradicts them. The same acquisition arrives as r1 and r2. Predict the distinct count at each step.",
       pressure+'''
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
''',
       "Two distinct high samples now qualify. Open review.svg in your browser. Inspect evidence.json for the raw graph. Only private.json includes the review inputs and expected decision. These relative filenames are written in the working directory and overwrite earlier files.",
       "What happens when the external controller refuses?",
       '''refused = job.review("inspect", current=True, controller=False)
assert refused.status == "veto"
print(refused.explain())''')

lesson("Construct a graph directly",
       "Two warehouse stations send reports about the same image of an aisle. Each station says that the aisle is clear. Each delivery connects a source, report ID, acquisition, model and assumption. Predict how many acquisitions these two assertions contribute.",
       '''from eager_kr import Observation, ObservationGraph, Procedure, Scenario

p = Procedure("bay-2", "v1", "aisle_free", "dispatch", "reroute", "observer")
g = ObservationGraph(p)
g = g.add(Observation("r1", "A", "east", "support"))
g = g.add(Observation("r2", "A", "west", "support"))
print(g.nodes())
for edge in g.edges():
    if "delivery/2" in edge:
        print(edge)
g.render("public-graph.svg")
g.export("aisle.json")
job = Scenario(p, sources=["east", "west"], proposer="dispatcher")
job.receive(ObservationGraph.load("aisle.json"))
result = job.review("dispatch", current=True)
print(result.steps)
assert result.support == ("A",)
''',
       "The graph retains both deliveries. The second cites the same A, so only one acquisition counts. The evidence-only SVG omits local grants. In a notebook, display g or result as the last expression in a cell.",
       "Add B to a new graph without modifying g.",
       '''other = g.add(Observation("r3", "B", "east", "support"))
assert len(g.rows) == 2
print(len(other.rows), "deliveries")''')

lesson("Interpret measurements",
       "A cold-chain logger reports degrees Celsius. The illustrative policy supports storage at or below five degrees. Predict which sign the boundary value receives and what happens when measurements use the wrong unit.",
       '''from eager_kr import Procedure, Rule, Scenario

rule = Rule("temperature", "C", "<=", 5)
p = Procedure("box-9", "v1", "temperature_ok", "store", "isolate", "temp-v1", rule)
job = Scenario(p, sources=["logger"], proposer="operator")
for value in (4.9, 5, 5.1):
    print(value, rule.interpret(value, "C"))
try:
    job.measure("bad", "A", "logger", 41, "F")
except ValueError as error:
    print(error)
assert not job.graph.rows
job.measure("r1", "A", "logger", 5, "C")
job.observe("r2", "B", "logger", "unknown")
result = job.review("store", current=True)
print(result.steps)
assert result.support == ("A",)
''',
       "Convert units before submitting data. Use observe for an authenticated external classification. An unknown assertion remains visible and contributes no sign. The library performs no calibration or unit conversion.",
       "Change the comparison to strict less than. Does five still support storage?",
       '''strict = Rule("temperature", "C", "<", 5)
assert strict.interpret(5, "C") == "violate"
print(strict.interpret(5, "C"))''')

lesson("Follow disagreement over time",
       "A camera can send more than one report about the same frame. Examine all prefixes of a seal review, including the empty graph. Predict what happens when a third frame contradicts the first two.",
       seal+'''
job.grant("release")
job.measure("r4", "C", "camera", 0.12, "ratio")
history = job.history("release", current=True)
for i, result in enumerate(history):
    print(i, result.support, result.violate, result.status)
assert [x.status for x in history] == ["hold", "hold", "hold", "review", "hold"]
print(result.decision.accepted_reports)
''',
       "The final review retains A and B on the supporting side and C on the violating side. A contrary sign blocks both operations even if it occurs once. History applies the current grants and local inputs to every prefix. Save individual reviews to preserve earlier permissions.",
       "Can one more favorable frame remove the disagreement?",
       '''job.measure("r5", "D", "camera", 0.01, "ratio")
result = job.review("release", current=True)
assert result.status == "hold"
print(result.explain())''')

lesson("Inspect a permission",
       "A camera sends two images whose defect scores indicate an intact seal. A supervisor has permission to reinspect a defective seal. Predict whether this grant applies and whether a different request has permission.",
       seal+'''
a = job.authorization("reinspect")
print(a)
job.grant(a)
result = job.review("reinspect", current=True)
print(result.explain())
assert result.permission == "inapplicable"
print(job.review("release", current=True).permission)
job.grant("release")
for flag in (None, False, True):
    print(flag, job.review("release", current=True, controller=flag).status)
''',
       "The evidence favors release. The grant belongs to the violation branch. A release request needs its own local grant. The three controller inputs simulate pending, refusal and passage. Never infer permission from a peer file.",
       "Revoke release. Does a passing controller override revocation?",
       '''job.revoke("release")
result = job.review("release", current=True, controller=True)
assert result.permission == "missing" and result.controller == "not reached"
print(result.explain())''')

lesson("Explain a compound decision",
       "A camera sends the robot two recommendations. The planner asks whether the robot should realign a probe and whether it should also brace the socket. The first bit indicates realignment and the second bracing. Inspect two reports from different frames that agree on realignment. Predict whether the full motion can be selected.",
       '''from eager_kr import Authority, Binding, EvidenceGraph, Receiver, Report, ReviewPolicy, Scope

scope = Scope("trial", "v2", "insertion")
align = Binding("v2", "insertion", "1", "realign")
both = Binding("v2", "insertion", "11", "realign_brace")
auth = Authority(proposers={"planner"}, approvals={align, both})
receiver = Receiver(ReviewPolicy(2), permit={("camera", "pose")},
                    bindings={align, both}, authority=auth)
g = EvidenceGraph([Report("h1", "A", "camera", *scope, "pose", "10"),
                   Report("h2", "B", "camera", *scope, "pose", "11")])
receiver.merge(g)
for query, operation in [("alignment", "realign"), ("joint", "realign_brace")]:
    d = receiver.review(scope, query=query, operation=operation,
                        proposer="planner", current=True)
    print(query, d.label, d.status, d.reasons, d.context.grant_present)
assert d.status == "hold"
''',
       "The component query reads the first bit. The joint query compares full vectors. The controller receives no joint request. Each operation has its own binding. The low-level graph stores symbolic reports. Scalar measurement rules would lose the second bit.",
       "What if both reports recommend 11? Start a new receiver for this alternative.",
       '''other = Receiver(ReviewPolicy(2), permit=receiver.permit,
                 bindings=receiver.bindings, authority=auth)
other.merge(EvidenceGraph([r._replace(sign="11") for r in g.reports]))
d = other.review(scope, query="joint", operation="realign_brace",
                 proposer="planner", current=True)
assert d.status == "review"
print(d.context.binding)''')

lesson("Exchange evidence between agents",
       "Two warehouse stations report on the same aisle. A dispatcher trusts both sources. Predict whether their combined evidence carries either station’s permissions.",
       '''from eager_kr import ObservationGraph, Procedure, Scenario

p = Procedure("bay-2", "v1", "aisle_free", "dispatch", "reroute", "observer")
for station, sample in [("east", "A"), ("west", "B")]:
    sender = Scenario(p, sources=[station], proposer="operator")
    sender.observe("report-" + station, sample, station, "support")
    sender.grant("dispatch")
    sender.graph.export(station + ".json")

job = Scenario(p, sources=["east", "west"], proposer="dispatcher")
for station in ("east", "west", "west"):
    # These files are trusted fixtures. Authenticate real senders first.
    job.receive(ObservationGraph.load(station + ".json"))
result = job.review("dispatch", current=True)
print(result.steps, result.support, result.permission)
assert not job.authorizations and result.permission == "missing"
''',
       "A third delivery repeats west’s assertion. The receiver retains A and B once each. Matching procedure metadata prevents relabeling. Receiver-local grants are separate. Use the advanced API for multiple scopes and the research exchange profiles.",
       "Allow dispatch locally and inspect the result.",
       '''job.grant("dispatch")
result = job.review("dispatch", current=True)
assert result.status == "review"
print(result.explain())''')

lesson("Diagnose a hold",
       "A gauge sends two different measurements under the same report ID. The receiver cannot tell which assertion the ID identifies. Predict whether the original survives.",
       pressure+'''
job.grant("inspect")
job.measure("r1", "A", "gauge", 87, "kPa")
job.measure("r2", "B", "gauge", 91, "kPa")
job.measure("r3", "C", "other", 93, "kPa")
job.measure("r1", "D", "gauge", 98, "kPa")
result = job.review("inspect", current=True)
for row, reason in zip(result.graph.rows, result.steps):
    print(row.report, row.acquisition, reason)
print(result.decision.rejected_reports)
print(result.explain())
assert result.violate == ("B",)
''',
       "The conflicting report ID invalidates both payloads. The unapproved source is excluded. Retain the full history for investigation. Assigning new identities to copies would corrupt corroboration.",
       "Add a valid new sample, then mark the readings stale.",
       '''job.measure("r4", "E", "gauge", 89, "kPa")
result = job.review("inspect", current=False)
assert result.status == "hold" and result.permission == "granted"
print(result.explain())''')

lesson("Design and replay your application",
       "Write down the condition, units, threshold boundary, both operations, source identities, proposer, required acquisitions and the expected outcomes before coding. This example uses a minimum fill mass. Adapt each field to your own domain.",
       '''from eager_kr import Inspection, Procedure, Rule, Scenario

p = Procedure("batch-6", "v3", "fill_ok", "label", "weigh_again",
              "scale-v1", Rule("mass", "g", ">=", 100))
job = Scenario(p, sources=["scale"], proposer="operator", minimum=2)
job.grant("label")
for i, grams in enumerate((100, 102)):
    job.measure(f"report-{i}", f"sample-{i}", "scale", grams, "g")
result = job.review("label", current=True)
result.save("private.json")
result.graph.export("evidence.json")
result.render("review.svg")
job.revoke("label")
replayed = Inspection.replay("private.json")
print(replayed.explain())
print("Live after revocation", job.review("label", current=True).status)
assert replayed == result and replayed.status == "review"
''',
       "Replay reconstructs an isolated historical review and checks its trace. It leaves the live scenario unchanged. A matching trace cannot authenticate the record. Load private.json into the playground and compare the report IDs, grant and decision.",
       "Can a fresh receiver inherit permissions from evidence.json?",
       '''from eager_kr import ObservationGraph
fresh = Scenario(p, sources=["scale"], proposer="operator")
fresh.receive(ObservationGraph.load("evidence.json"))
check = fresh.review("label", current=True)
assert check.permission == "missing"
print(check.explain())''')


def run(code, namespace):
    output = StringIO()
    with redirect_stdout(output):
        exec(code, namespace)
    return output.getvalue()


def build():
    cells = []
    concepts = [
        "The gauge sends the reading. The receiver compares that value with the limit. The word violate describes the condition being tested. It does not mean the supervisor did anything wrong.",
        "The supervisor supplies the request. The person configuring the receiver decides which requests the supervisor is allowed to make. The grant records that permission. Each measurement still needs a separate identity.",
        "The east and west stations are sources. A is the image they both saw. A report is a message about an image. The two stations can therefore send different messages without producing a second image.",
        "The logger supplies a number and its unit. The receiver applies the comparison you specify. EAGER cannot infer whether an unlabeled number is a measurement in Celsius or Fahrenheit.",
        "The receiving computer remembers each report, including copies. You can inspect what it would have concluded after the first message, after the first two messages and after every subsequent message.",
        "A local permission names both an operation and the condition under which the supervisor may request it. The camera reports what it sees. Its assessment cannot give anyone permission to release a package.",
        "The camera encodes each recommendation with two digits. For example, 10 means realign without bracing. The receiver can answer the planner’s first question even if the two images disagree on the second digit.",
        "Each station saves its own reports. The dispatcher reads both files into a separate receiving computer. The dispatcher decides which sources to accept and which operations to permit locally.",
        "The receiver checks message identities before counting measurements. A mistaken identifier can change the interpretation of an earlier message. This is why the receiver retains the original reports.",
        "A scale reports the mass of each sample. The operator asks to label the batch. A saved review records what the receiver knew at that time. You can revisit that decision after the operator loses permission."
    ]
    def cell(kind, body, output=""):
        c = dict(cell_type=kind, metadata={}, source=body.splitlines(True))
        if kind == "code":
            c.update(execution_count=None, outputs=[dict(output_type="stream", name="stdout", text=output.splitlines(True))] if output else [])
        cells.append(c)

    cell("markdown", "# EAGER 0.3.0 · Hands-on course\nUse a Python 3.10+ kernel with eager-kr 0.3.0 installed. Run in a new working directory. Examples write and replace local files. All values are synthetic. Review JSON and SVG files contain local information. No equipment is connected.")
    original = Path.cwd()
    for i,(title,intro,code,outcome,question,answer) in enumerate(lessons,1):
        ns = {}
        with TemporaryDirectory() as tmp:
            try:
                os.chdir(tmp)
                output = run(code, ns)
                expected = run(answer, ns)
            finally:
                os.chdir(original)
        cell("markdown", f"## {i}. {title}\n{intro}\n\n{concepts[i-1]}")
        cell("code", code, output)
        if i != 7:
            cell("code", "from IPython.display import display\ndisplay(result)\n")
        cell("markdown", outcome+"\n\n**Exercise** "+question)
        cell("code", answer, expected)
    book = dict(cells=cells, nbformat=4, nbformat_minor=4,
                metadata=dict(kernelspec=dict(display_name="Python 3",language="python",name="python3")))
    (ROOT/"eager-kr/docs/course.ipynb").write_text(json.dumps(book,indent=1)+"\n", encoding="utf8", newline="\n")
    (ROOT/"eager-kr/examples/inspect_line.py").write_text(lessons[1][2],encoding="utf8",newline="\n")
    build_intro()


def build_intro():
    """Use actual return values and stdout from the two published programs."""
    import re
    package = ROOT / "eager-kr"
    source = (package/"examples/first_review.py").read_text(encoding="utf8")
    agent = (package/"examples/agent_review.py").read_text(encoding="utf8")
    parts = re.split(r"^# [1-5]\. .*?\n", source, flags=re.M)
    assert len(parts) == 6
    namespace, frames = {}, []
    for i, part in enumerate(parts[1:]):
        code = ((parts[0] if i == 0 else "") + part).strip()
        output = run(code, namespace)
        frame = dict(code=code, output=output.rstrip())
        if i == 1:
            grant = namespace["permission"]
            frame.update(proposer=grant.proposer, grant=grant.operation,
                         minimum=namespace["job"].minimum)
        if i >= 2:
            result = namespace["result"]
            frame.update(rows=result.graph.to_dict()["rows"], ids=result.violate,
                         status=result.status, minimum=namespace["job"].minimum)
        frames.append(frame)
    assert [f["status"] for f in frames[2:]] == ["hold", "hold", "review"]
    assert [f["ids"] for f in frames[2:]] == [("A",), ("A",), ("A","B")]
    assert result.controller == "pending"
    full = run(source, {})
    assert full == "".join(f["output"]+"\n" for f in frames)
    assert "Ready to ask" not in run(source.replace("value=91", "value=74"), {})
    agent_output = run(agent, {})
    assert agent_output.endswith("Final status: veto\n")
    blocked = run(agent.replace('job.grant("inspect")',''), {})
    assert blocked.endswith("Final status: hold\n") and "Controller received" not in blocked

    def snippet(label, content):
        return ('<div class="file"><span>'+escape(label)+'</span>'
                '<button data-copy>Copy</button></div><pre tabindex="0">'+escape(content.strip())+'</pre>')

    rows = "".join("<tr>"+"".join(f"<td>{escape(str(r[k]))}</td>"
                   for k in ("report","acquisition","source","value","unit"))+"</tr>"
                   for r in frames[-1]["rows"])
    page = (package/"validation/course.template").read_text(encoding="utf8")
    prefix, body = page.split("<!--FIRST-->")
    intro, body = body.split("<!--SECOND-->")
    integration, suffix = body.split("<!--END-->")
    common = dict(install=snippet("Terminal", """git clone https://github.com/EAGER-KR/robot-evidence.git
cd robot-evidence
python -m pip install ./eager-kr
python eager-kr/examples/first_review.py"""),
        export=snippet("Optional · add at the end of first_review.py", """print(result.explain())
result.render("review.svg")
result.graph.export("evidence.json")
result.save("private.json")"""), rows=rows,
        frames=json.dumps(frames).replace("<", r"\u003c"),
        command=snippet("Terminal","python eager-kr/examples/agent_review.py"),
        function=snippet("From agent_review.py", agent[agent.index("def process_request"):agent.index("procedure =")]))
    for filename, body, title, code, stdout in [
        ("guide.html",intro,"Getting started",source,full),
        ("agent.html",integration,"Agent integration",agent,agent_output)]:
        active = 'aria-current="page"'
        data = dict(common, title=title, first=active if body==intro else "",
                    second=active if body==integration else "",
                    code=snippet("first_review.py" if body==intro else "agent_review.py",code),
                    output=escape(stdout.rstrip()))
        rendered = prefix+body+suffix
        for key,value in data.items():
            rendered = rendered.replace("{{"+key+"}}",value)
        assert "{{" not in rendered
        (ROOT/filename).write_text(rendered,encoding="utf8",newline="\n")



if __name__ == "__main__":
    build()
