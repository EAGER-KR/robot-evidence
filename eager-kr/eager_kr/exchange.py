"""Closed, named-node exchange profile. Local grants never travel with this graph."""

import json
import re
from io import BytesIO

import networkx as nx
from rdflib import Graph, Namespace, URIRef

from .graph import EvidenceGraph, Report


def require(condition):
    if not condition:
        raise ValueError("Malformed EAGER graph")


def profile(g):
    # H2 exchange profile. Reject names that would change URI semantics.
    for value in (*g.tools, *(v for r in g.reports for v in r)):
        if not re.fullmatch(r"[A-Za-z0-9_:@.~-]+", value) or value in (".", ".."):
            raise ValueError("Use stable ASCII identifiers")
    return g


def encode(g, fmt):
    fmt = "json-ld" if fmt == "jsonld" else fmt
    return put((g.reports, g.tools), fmt)


def decode(data, fmt):
    fmt = "json-ld" if fmt == "jsonld" else fmt
    return EvidenceGraph(*get(data, fmt))


def _local(value):
    if isinstance(value, dict):
        require("@context" not in value and "@import" not in value)
        for x in value.values():
            _local(x)
    elif isinstance(value, list):
        for x in value:
            _local(x)


NS = "https://example.org/kr/"
R = Namespace(NS)
formats = ("nt", "json-ld", "graphml")


def put(msg, fmt):
    require(fmt in formats)
    rows, tools = msg
    profile(EvidenceGraph(rows, tools))
    if fmt == "graphml":
        g = nx.DiGraph()

        def ref(kind, value):
            node = kind + ":" + value
            g.add_node(node, kind=kind, value=value)
            return node

        v = ref("version", "V1")
        a = ref("assumption", "fixed")
        g.add_edge(v, a, role="checks")
        g.add_edge(v, ref("tool", tools[0]), role="uses")
        g.add_edge(a, ref("tool", tools[1]), role="fallback", version="V1")
        for i, t in enumerate(rows):
            # Delivery vertices avoid collapse on repeated h, even on inconsistent payloads.
            d = "d" + str(i)
            g.add_node(d, kind="delivery", order=i, h=t.h, sign=t.sign)
            for name in Report._fields[1:-1]:
                g.add_edge(d, ref(name, getattr(t, name)), role=name)
        return b"\n".join(x.encode() for x in nx.generate_graphml(g, prettyprint=False))
    graph = Graph()

    def link(u, p, v):
        graph.add((R[u], R[p], R[v]))

    link("version/V1", "checks", "assumption/fixed")
    link("version/V1", "uses", "tool/" + tools[0])
    link("version/V1", "fallback", "binding/0")
    link("binding/0", "condition", "assumption/fixed")
    link("binding/0", "target", "tool/" + tools[1])
    for i, t in enumerate(rows):
        for name, value in t._asdict().items():
            link("delivery/" + str(i), name, name + "/" + value)
    return graph.serialize(format=fmt, encoding="utf-8")


def get(data, fmt):
    require(fmt in formats and isinstance(data, bytes))
    if fmt == "json-ld":
        _local(json.loads(data))
    if fmt == "graphml":
        xml = data.decode("utf8").upper()
        require("<!DOCTYPE" not in xml and "<!ENTITY" not in xml and chr(0) not in xml)
    by_order = {}
    if fmt == "graphml":
        g = nx.read_graphml(BytesIO(data))

        def refs(d):
            edges = {}
            for _, dst, p in g.out_edges(d, data=True):
                require(p["role"] not in edges)
                edges[p["role"]] = g.nodes[dst]["value"]
            return edges

        v = refs("version:V1")
        require(v["checks"] == "fixed")
        tools = (v["uses"], refs("assumption:fixed")["fallback"])
        require(g["assumption:fixed"]["tool:" + tools[1]]["version"] == "V1")
        for d, node in g.nodes(data=True):
            if node["kind"] == "delivery":
                require(node["order"] not in by_order)
                by_order[node["order"]] = Report(
                    h=node["h"], sign=node["sign"], **refs(d)
                )
    else:
        graph = Graph().parse(data=data, format=fmt)

        def read(s, key, kind):
            (value,) = graph.objects(s, R[key])
            prefix = NS + kind + "/"
            require(isinstance(value, URIRef) and str(value).startswith(prefix))
            return str(value)[len(prefix) :]

        v = R["version/V1"]
        (binding,) = graph.objects(v, R.fallback)
        require(
            read(v, "checks", "assumption")
            == read(binding, "condition", "assumption")
            == "fixed"
        )
        tools = (read(v, "uses", "tool"), read(binding, "target", "tool"))
        for d in graph.subjects(R.h, None):
            i = int(str(d).rsplit("/", 1)[1])
            require(i not in by_order and str(d) == NS + "delivery/" + str(i))
            by_order[i] = Report(*(read(d, k, k) for k in Report._fields))
    require(sorted(by_order) == list(range(len(by_order))))
    g = profile(EvidenceGraph(tuple(by_order[i] for i in range(len(by_order))), tools))
    return list(g.reports), g.tools
