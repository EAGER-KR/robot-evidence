"""EAGER • Evidence and Authority Graphs for Execution Review."""

from .audit import Decision, ReviewContext
from .authority import Authority
from .graph import Binding, EvidenceGraph, Report, Scope
from .merge import Combined, Summary, summarize
from .policy import Receiver, ReviewPolicy

from .simple import Eager

from .studio import (
    Authorization, Inspection, Observation, ObservationGraph, Procedure, Request, Rule, Scenario,
)

__all__ = [
    "Authorization", "Inspection", "Observation", "ObservationGraph",
    "Procedure", "Request", "Rule", "Scenario",
    "Eager",
    "Authority",
    "Binding",
    "Combined",
    "Decision",
    "EvidenceGraph",
    "Receiver",
    "Report",
    "ReviewContext",
    "ReviewPolicy",
    "Scope",
    "Summary",
    "summarize",
]
__version__ = "0.3.0"
