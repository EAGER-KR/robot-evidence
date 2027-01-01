"""Dependency-free, printable provenance and review diagrams."""
from html import escape


def diagram(graph, review=None):
    p = graph.procedure
    count = max(1, len(graph.rows))
    bottom = 134 + 86 * count
    height = bottom + (230 if review else 90)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="{height}" '
           f'viewBox="0 0 1040 {height}" role="img"><title>Evidence for {p.assumption}</title>',
           '<rect width="100%" height="100%" fill="#f6f7f4"/>',
           '<defs><marker id="arrow" markerWidth="6" markerHeight="6" refX="5" refY="3" '
           'orient="auto"><path d="M0 0L6 3L0 6" fill="#506979"/></marker></defs>']

    def text(x, y, s, width, color="#183247", size=16):
        s = str(s)
        fit = f' textLength="{width}" lengthAdjust="spacingAndGlyphs"' if len(s)*size*.57 > width else ""
        out.append(f'<text x="{x}" y="{y}" fill="{color}" font-family="sans-serif" '
                   f'font-size="{size}"{fit}>{escape(s)}</text>')

    def box(x, y, w, title, value, color="#176857"):
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="60" rx="8" fill="white" stroke="{color}"/>')
        text(x+12, y+22, title, w-24, color, 13)
        text(x+12, y+45, value, w-24)

    def line(x, y, x2, y2):
        out.append(f'<path d="M{x} {y}L{x2} {y2}" stroke="#506979" marker-end="url(#arrow)"/>')

    text(24, 32, f"EAGER   /   {p.attempt}   /   {p.version}   /   {p.assumption}", 985, size=22)
    rule = p.rule
    detail = f"{rule.metric} {rule.operator} {rule.limit} {rule.unit}" if rule else "symbolic assertions"
    text(24, 60, f"{p.model}   ·   {detail}   ·   support → {p.operation}   ·   violate → {p.recovery}", 982)
    for i, label in enumerate(("Source / assertion", "Acquisition / input", "Interpretation", "Review of delivery")):
        text(24+i*256, 104, label, 224, "#526575", 14)
    if not graph.rows:
        text(24, 160, "No observations yet", 500)
    for i, r in enumerate(graph.rows):
        y = 122+i*86
        value = f"{r.value} {r.unit}" if r.value is not None else "symbolic"
        box(24, y, 220, r.source, r.report)
        box(280, y, 220, r.acquisition, value)
        box(536, y, 220, p.model, r.verdict, "#973053" if r.verdict == "violate" else "#176857")
        box(792, y, 220, f"Delivery {i+1}", review.steps[i] if review else "unreviewed")
        for x in (244, 500, 756):
            line(x, y+30, x+34, y+30)
    y = bottom
    if review:
        c = review.decision.context
        text(24, y, f"PRIVATE   /   {c.proposer}   /   current = {review.request.current}   /   grants = "
             + (", ".join(f"{a.when} → {a.operation}" for a in review.authorizations) or "none"), 986)
        box(24, y+22, 220, f"Distinct IDs · need {c.min_acquisitions}",
            f"{len(review.support)} support / {len(review.violate)} violate")
        box(280, y+22, 220, "Evidence favors", review.candidate or "undecided")
        box(536, y+22, 220, f"Grant for {review.request.operation}", review.permission)
        box(792, y+22, 220, "Controller", review.controller)
        for x in (244, 500, 756):
            line(x, y+52, x+34, y+52)
        text(24, y+123, f"{review.status.upper()}   /   {review.request.operation}", 970, "#8d2443", 24)
        for i, reason in enumerate(review.reasons):
            text(24, y+155+i*25, reason, 970)
    else:
        text(24, y+26, "Evidence only. This graph contains no local permissions or controller result.", 975)
    return "".join(out) + "</svg>"
