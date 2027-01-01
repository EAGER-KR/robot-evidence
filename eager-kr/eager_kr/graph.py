"""Authenticated reports. Local procedure bindings and grants stay at the receiver."""

from dataclasses import dataclass
from typing import NamedTuple


class Report(NamedTuple):
    h: str
    e: str
    issuer: str
    attempt: str
    version: str
    assumption: str
    model: str
    sign: str


class Scope(NamedTuple):
    attempt: str
    version: str
    assumption: str


class Binding(NamedTuple):
    version: str
    assumption: str
    label: str
    operation: str


@dataclass(frozen=True)
class EvidenceGraph:
    reports: tuple[Report, ...] = ()
    tools: tuple[str, str] = ("approach1", "brace1")

    def __post_init__(self):
        object.__setattr__(self, "reports", tuple(self.reports))
        object.__setattr__(self, "tools", tuple(self.tools))
        if len(self.tools) != 2 or not all(type(t) is str and t for t in self.tools):
            raise ValueError("Expected two named tools")
        for r in self.reports:
            if not isinstance(r, Report) or not all(type(x) is str and x for x in r):
                raise ValueError("Each report requires eight nonempty string fields")
            if r.sign not in ("support", "violate", "unknown", "00", "01", "10", "11"):
                raise ValueError("Unknown verdict")

    def merge(self, other):
        if self.tools != other.tools:
            raise ValueError("Incompatible tool bindings")
        return EvidenceGraph(self.reports + other.reports, self.tools)

    @classmethod
    def load(cls, path):
        from pathlib import Path

        from .exchange import decode

        p = Path(path)
        return decode(p.read_bytes(), p.suffix[1:])

    def encode(self, fmt):
        from .exchange import encode

        return encode(self, fmt)
