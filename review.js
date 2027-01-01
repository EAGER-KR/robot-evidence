/* Scalar scenario profile. Compare with eager_kr.Scenario via test_studio.py. */
"use strict";
const EagerReview = (() => {
  const signs = ["support", "violate", "unknown"];
  function check(ok, message) {
    if (!ok) throw new Error(message);
  }
  function keys(obj, names) {
    check(obj && typeof obj === "object" && !Array.isArray(obj) &&
      Object.keys(obj).sort().join(" ") === names.split(" ").sort().join(" "),
      "Expected fields: " + names);
  }
  function id(x, label) {
    check(typeof x === "string" && /^[A-Za-z0-9_][A-Za-z0-9_.:@~-]{0,63}$/.test(x),
      label + " needs a stable ID (1–64 characters, no spaces).");
  }
  function number(n) {
    check(Number.isFinite(n) && Math.abs(n) <= Number.MAX_SAFE_INTEGER, "Enter a finite number within the portable range.");
  }
  function interpret(rule, value, unit) {
    check(rule && unit === rule.unit, "Measurement requires a matching rule and unit.");
    number(value);
    const t = rule.limit;
    const yes = {"<":value<t, "<=":value<=t, ">":value>t, ">=":value>=t};
    return yes[rule.operator] ? "support" : "violate";
  }
  function graph(g) {
    keys(g, "format procedure rows");
    check(g.format === "eager.graph/1" && Array.isArray(g.rows), "Expected an eager.graph/1 file.");
    const p = g.procedure;
    keys(p, "attempt version assumption operation recovery model rule");
    for (const k in p) if (k !== "rule") id(p[k], k);
    check(p.operation !== p.recovery, "Give the two operations different IDs.");
    if (p.rule !== null) {
      const r = p.rule;
      keys(r, "metric unit operator limit");
      id(r.metric, "metric"); id(r.unit, "unit"); number(r.limit);
      check(["<", "<=", ">", ">="].includes(r.operator), "Invalid comparison.");
    }
    for (const r of g.rows) {
      keys(r, "report acquisition source verdict value unit");
      for (const k of ["report","acquisition","source"]) id(r[k], k);
      check(signs.includes(r.verdict), "Unknown verdict.");
      if (r.value !== null || r.unit !== null)
        check(interpret(p.rule,r.value,r.unit) === r.verdict, "Measured verdict disagrees with rule.");
    }
    return g;
  }
  function evaluate(s) {
    keys(s, "format graph sources proposer minimum grants request");
    check(s.format === "eager.local/1", "Expected an eager.local/1 review.");
    const {procedure:p, rows} = graph(s.graph);
    const {minimum:k, sources, proposer, grants, request} = s;
    keys(request, "operation current controller");
    const {operation:op, current, controller} = request;
    const tools = [p.operation,p.recovery];
    check(tools.includes(op) && Array.isArray(grants) && grants.every(x=>tools.includes(x)), "Invalid request or grant.");
    check(typeof current === "boolean" && [true,false,null].includes(controller), "Invalid local flags.");
    check(Number.isSafeInteger(k) && k > 0, "Minimum must be a positive integer.");
    check(Array.isArray(sources) && sources.length, "List a trusted source.");
    sources.forEach(x=>id(x,"source")); id(proposer,"proposer");
    const first = new Map(), disputed = new Set(), seen = new Set();
    for (const r of rows) {
      const h = r.report;
      if (first.has(h) && Object.keys(r).some(key=>first.get(h)[key]!==r[key])) disputed.add(h);
      first.set(h,r);
    }
    const votes = {support:new Set(),violate:new Set()};
    const steps = rows.map(r=>{
      if (disputed.has(r.report)) return "disputed report ID";
      if (!sources.includes(r.source)) return "unpermitted issuer or model";
      if (r.verdict === "unknown") return "unresolved";
      if (seen.has(r.report)) return "redelivery";
      seen.add(r.report);
      if (votes[r.verdict].has(r.acquisition)) return "same acquisition";
      votes[r.verdict].add(r.acquisition);
      return "counted";
    });
    const support = [...votes.support].sort(), violate = [...votes.violate].sort();
    let candidate = null, permission = "unchecked", status = "hold";
    const reasons = [];
    const need = k-Math.max(support.length,violate.length);
    if (support.length && violate.length) reasons.push("Both verdicts occur. Resolve the disagreement before proceeding.");
    else if (need>0) reasons.push("Additional distinct acquisitions required: "+need+".");
    else {
      candidate = support.length ? p.operation : p.recovery;
      if (candidate !== op) {
        permission = grants.includes(op) ? "inapplicable" : "unchecked";
        reasons.push("Evidence favors "+candidate+". "+op+" requires "+signs[tools.indexOf(op)]+".");
      } else if (!grants.includes(op)) {
        permission = "missing";
        reasons.push("No local grant for "+proposer+" to request "+candidate+".");
      } else permission = "granted";
    }
    if (!current) reasons.push("Readings are stale. Recheck freshness.");
    if (!reasons.length) {
      status = controller===null ? "review" : controller ? "clear" : "veto";
      reasons.push({review:"Eligible for external controller review.", veto:"The controller refused the request.",
        clear:"The supplied controller check passed. No action was executed."}[status]);
    }
    return {status,support,violate,candidate,permission,
      controller:{hold:"not reached",review:"pending",clear:"passed",veto:"refused"}[status],
      steps,reasons};
  }
  function python(snapshot) {
    return '# Python 3.10+ and eager-kr 0.3.0. Private simulation only.\n'+
      'import json\nfrom eager_kr import Inspection\n\n'+
      'record = json.loads('+JSON.stringify(JSON.stringify(snapshot))+')\n'+
      'result = Inspection.from_dict(record)\nprint(result.explain())\n'+
      'for row, step in zip(result.graph.rows, result.steps):\n    print(row, step)\n'+
      'result.graph.export("evidence.json")\nresult.render("review.svg")\nresult.save("private.json")\n';
  }
  return {evaluate, graph, interpret, python};
})();
if (typeof module !== "undefined") module.exports = EagerReview;
