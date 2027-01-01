"""A readable directed graph for both evidence and private decisions."""
from html import escape
from textwrap import wrap


def observations(graph):
    groups = {}
    for index, row in enumerate(graph.rows):
        groups.setdefault(row.acquisition, []).append((index, row))
    return groups


def meaning(p):
    r = p.rule
    if r is None:
        return f'The source supplies its assessment of the condition "{p.assumption}".'
    relation = {"<": "below", "<=": "at most", ">": "above", ">=": "at least"}[r.operator]
    return (f'The condition "{p.assumption}" means that {r.metric} is {relation} '
            f'{r.limit} {r.unit}. EAGER compares measured values with this limit.')


def describe(row, step):
    value = f"{row.value} {row.unit}" if row.value is not None else "a symbolic assessment"
    sign = {"support": "the condition holds", "violate": "the condition fails",
            "unknown": "the condition is unresolved"}[row.verdict]
    how = "The rule indicates" if row.value is not None else "The source reports"
    effect = {
        "counted": "EAGER counts this observation once for that conclusion.",
        "redelivery": "EAGER has already received this exact report and does not count it again.",
        "same acquisition": "EAGER already counted this observation when it received a previous report. It does not count it twice.",
        "unresolved": "EAGER cannot count an uncertain assessment.",
        "unpermitted issuer or model": "EAGER excludes this source or model under the local policy.",
        "disputed report ID": "Different reports share this ID. EAGER excludes all of them.",
    }
    return (f'The source "{row.source}" sent report {row.report} about observation {row.acquisition} '
            f'with {value}. {how} that {sign}. {effect[step]}')


def explanation(review):
    c = review.decision.context
    req = review.request
    p = review.graph.procedure
    k = c.min_acquisitions
    plus, minus = review.support, review.violate
    ids = lambda values: ", ".join(values) or "none"
    noun = "observation" if k == 1 else "observations"
    lines = [
        f'The requester "{c.proposer}" asks the receiver to consider the operation "{req.operation}". {meaning(p)}',
        f'EAGER requires {k} distinct {noun} with the same assessment and no contrary evidence. '
        + (f'The observations that support the condition are {ids(plus)}. ' if plus
           else "No observations support the condition. ")
        + (f'The following observations contradict the condition: {ids(minus)}.' if minus
           else "No observations contradict the condition.")
    ]
    if plus and minus:
        lines.append("EAGER withholds the request because the observations disagree. "
                     "More agreement alone cannot remove this conflict.")
    elif not review.candidate:
        missing = k - max(len(plus), len(minus))
        noun = "observation" if missing == 1 else "observations"
        lines.append(f"EAGER needs {missing} more distinct {noun} with a consistent assessment.")
    elif review.candidate != req.operation:
        condition = "holds" if req.operation == p.operation else "fails"
        lines.append(f'The evidence favors "{review.candidate}". The procedure allows '
                     f'"{req.operation}" only when the condition {condition}.')
        if review.permission == "inapplicable":
            lines.append("The existing permission therefore does not apply.")
    elif review.permission == "missing":
        lines.append(f'The evidence favors "{req.operation}", but the requester lacks local '
                     "permission to request it.")
    else:
        lines.append(f'The evidence favors "{req.operation}" and the requester has local permission.')
    if not req.current:
        lines.append("The caller has marked the readings as stale.")
    lines.append({"hold": "EAGER holds the request and does not consult the controller.",
                  "review": "EAGER can refer the request to the controller. Its response is pending.",
                  "veto": "The controller refused the request.",
                  "clear": "The controller approved the request. EAGER executed no action."}[review.status])
    return tuple(lines)


def diagram(graph, review=None):
    p = graph.procedure
    parts = []
    ink, green, wine = "#19374a", "#096453", "#8d2041"

    def text(x, y, s, width, color=ink, size=17):
        s = str(s)
        fit = f' textLength="{width}" lengthAdjust="spacingAndGlyphs"' if len(s)*size*.57 > width else ""
        parts.append(f'<text x="{x}" y="{y}" fill="{color}" font-family="sans-serif" '
                     f'font-size="{size}"{fit}>{escape(s)}</text>')

    def box(x, y, w, title, value, color=green):
        parts.append(f'<rect x="{x}" y="{y-32}" width="{w}" height="64" rx="9" fill="white" stroke="{color}"/>')
        text(x+12, y-7, title, w-24, color, 15)
        text(x+12, y+18, value, w-24)

    def edge(x, y, end, dest, verb):
        parts.append(f'<path d="M{x} {y}h109 L{end-14} {dest}H{end-2}m-7 -5l7 5l-7 5" '
                     f'fill="none" stroke="{ink}" stroke-width="1.7"/>')
        text(x+12, y-8, verb, 92, ink, 15)

    def paragraph(y, line, color=ink):
        for s in wrap(line, 94):
            text(24, y, s, 954, color)
            y += 23
        return y+6

    text(24, 34, f"EAGER   /   {p.attempt}   /   {p.version}   /   {p.assumption}", 960, size=22)
    y = paragraph(66, meaning(p))
    y = paragraph(y, "Read each arrow as a verb. Reports that point to the same observation refer to one sampling event.")
    if not graph.rows:
        y = paragraph(y, "The receiver has no reports yet.")
    for identity, group in observations(graph).items():
        end = y+43+(len(group)-1)*43
        for index, row in group:
            mid = y+43
            box(24, mid, 180, "Source", row.source)
            edge(204, mid, 343, mid, "sent")
            value = f"{row.value} {row.unit}" if row.value is not None else "symbolic"
            box(343, mid, 230, f"Report {row.report}", value)
            edge(573, mid, 762, end, "describes")
            y += 86
        box(762, end, 217, "Observation", identity)
    y += 20
    if review:
        y = paragraph(y, f'How EAGER evaluated each report using {p.model}', green)
        for row, step in zip(graph.rows, review.steps):
            y = paragraph(y, describe(row, step))
        y += 12
        text(24, y, f"Private review   /   {review.status.upper()}", 954, wine, 21)
        y += 32
        for sentence in explanation(review):
            y = paragraph(y, sentence)
        grants = ", ".join(f"{a.operation} when the condition " +
                           ("holds" if a.when == "support" else "fails") for a in review.authorizations)
        y = paragraph(y, "The local permissions cover " + (grants or "no operations") + ".")
        y += 44
        box(24, y, 202, "Requester", review.decision.context.proposer)
        edge(226, y, 388, y, "asks for")
        box(388, y, 211, "Operation", review.request.operation)
        edge(599, y, 762, y, "receives")
        box(762, y, 217, "Review outcome", review.status, wine)
        y += 50
    else:
        y = paragraph(y, "This evidence graph includes observations and reports. The receiver keeps permissions and controller responses locally.")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="1004" height="{y}" '
            f'viewBox="0 0 1004 {y}" role="img"><title>Reports and observations for {p.assumption}</title>'
            '<rect width="100%" height="100%" fill="#f6f8f6"/>' + "".join(parts) + "</svg>")
