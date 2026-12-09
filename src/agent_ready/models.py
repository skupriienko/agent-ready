"""Immutable report and pillar models for agent-ready."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class PillarSpec:
    pillar_id: str
    title: str
    spec_ref: str
    max_points: int
    endpoints: tuple[str, ...]
    remediation_hint: str


@dataclass(frozen=True)
class PillarResult:
    pillar_id: str
    title: str
    spec_ref: str
    points: int
    max_points: int
    status: str
    details: str
    remediation: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "pillar_id": self.pillar_id,
            "title": self.title,
            "spec_ref": self.spec_ref,
            "points": self.points,
            "max_points": self.max_points,
            "status": self.status,
            "details": self.details,
            "remediation": self.remediation,
        }


def compute_grade(score: int) -> str:
    """Map 0-100 readiness score to a letter grade."""
    if score >= 95:
        return "A+"
    if score >= 85:
        return "A"
    if score >= 75:
        return "B"
    if score >= 60:
        return "C"
    if score >= 40:
        return "D"
    return "F"


@dataclass(frozen=True)
class ScanReport:
    target: str
    score: int
    max_score: int
    grade: str
    passed: bool
    min_score: int
    pillars: tuple[PillarResult, ...]
    remediations: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "target": self.target,
            "score": self.score,
            "max_score": self.max_score,
            "grade": self.grade,
            "passed": self.passed,
            "min_score": self.min_score,
            "pillars": [p.to_dict() for p in self.pillars],
            "remediations": list(self.remediations),
        }

    def to_markdown(self) -> str:
        lines = [
            f"# Agent-Ready Report: `{self.target}`",
            "",
            f"- **Score:** {self.score}/{self.max_score} ({self.grade})",
            f"- **CI Gate (`min_score={self.min_score}`):** {'PASS' if self.passed else 'FAIL'}",
            "",
            "| Pillar | Spec | Score | Status | Details |",
            "| :--- | :--- | :-: | :---: | :--- |",
        ]
        for p in self.pillars:
            lines.append(
                f"| `{p.pillar_id}` | {p.spec_ref} | {p.points}/{p.max_points} | {p.status} | {p.details} |"
            )
        if self.remediations:
            lines.extend(["", "## Remediations", ""])
            for idx, rem in enumerate(self.remediations, start=1):
                lines.append(f"{idx}. {rem}")
        return "\n".join(lines) + "\n"

    def to_sarif(self) -> dict[str, Any]:
        results = []
        for p in self.pillars:
            if p.points < p.max_points:
                results.append(
                    {
                        "ruleId": p.pillar_id,
                        "level": "error" if p.points == 0 else "warning",
                        "message": {"text": f"{p.title}: {p.details} | Fix: {p.remediation}"},
                        "locations": [
                            {
                                "physicalLocation": {
                                    "artifactLocation": {"uri": self.target},
                                }
                            }
                        ],
                    }
                )
        return {
            "$schema": "https://raw.githubusercontent.com/oasis-tcs/sarif-spec/main/sarif-2.1/schema/sarif-schema-2.1.0.json",
            "version": "2.1.0",
            "runs": [
                {
                    "tool": {
                        "driver": {
                            "name": "agent-ready",
                            "version": "1.0.0",
                            "informationUri": "https://github.com/skupriienko/agent-ready",
                        }
                    },
                    "results": results,
                }
            ],
        }
