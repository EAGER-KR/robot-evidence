"""EAGER • Evidence and Authority Graphs for Execution Review."""

from .audit import Decision
from .authority import Authority
from .graph import Binding, EvidenceGraph, Report, Scope
from .merge import Combined, Summary, summarize
from .policy import Receiver, ReviewPolicy

__all__ = [
    "Authority",
    "Binding",
    "Combined",
    "Decision",
    "EvidenceGraph",
    "Receiver",
    "Report",
    "ReviewPolicy",
    "Scope",
    "Summary",
    "summarize",
]
__version__ = "0.1.0"
