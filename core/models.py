from dataclasses import dataclass


@dataclass(frozen=True)
class ReportRow:
    student: str
    subject: str
    details: str
