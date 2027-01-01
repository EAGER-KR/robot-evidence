from dataclasses import dataclass


@dataclass(frozen=True)
class Decision:
    status: str
    label: str | None
    operation: str | None
    supporting_evidence: tuple[str, ...]
    accepted_reports: tuple[str, ...]
    rejected_reports: tuple[tuple[str, str], ...]
    reasons: tuple[str, ...]

    @property
    def admitted(self):
        return self.status in ("review", "clear", "veto")

    @property
    def cleared(self):
        return self.status == "clear"

    @property
    def explanation(self):
        return ", ".join(self.reasons) or self.status
