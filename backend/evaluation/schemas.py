from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Literal


Verdict = Literal["SUPPORTED", "UNSUPPORTED", "NOT_FACTUAL"]


@dataclass(frozen=True)
class Evidence:
    id: str
    title: str
    content: str
    source: str = "synthetic_fixture"

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> "Evidence":
        return cls(
            id=str(value["id"]),
            title=str(value.get("title", "")),
            content=str(value["content"]),
            source=str(value.get("source", "synthetic_fixture")),
        )


@dataclass(frozen=True)
class EvaluationCase:
    id: str
    query: str
    evidence: list[Evidence]
    tags: list[str]

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> "EvaluationCase":
        evidence = [Evidence.from_dict(item) for item in value["evidence"]]
        ids = [item.id for item in evidence]
        if len(ids) != len(set(ids)):
            raise ValueError(f"case {value['id']!r} contains duplicate evidence ids")
        return cls(
            id=str(value["id"]),
            query=str(value["query"]),
            evidence=evidence,
            tags=[str(tag) for tag in value.get("tags", [])],
        )


@dataclass(frozen=True)
class SystemRun:
    case_id: str
    system: Literal["baseline", "insight"]
    run_id: int
    query: str
    evidence: list[Evidence]
    report: str
    review_iterations: int
    final_review_status: str
    duration_seconds: float

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> "SystemRun":
        return cls(
            case_id=str(value["case_id"]),
            system=value["system"],
            run_id=int(value["run_id"]),
            query=str(value["query"]),
            evidence=[Evidence.from_dict(item) for item in value["evidence"]],
            report=str(value["report"]),
            review_iterations=int(value.get("review_iterations", 0)),
            final_review_status=str(value.get("final_review_status", "NOT_REVIEWED")),
            duration_seconds=float(value.get("duration_seconds", 0.0)),
        )


@dataclass(frozen=True)
class ClaimJudgment:
    claim: str
    verdict: Verdict
    evidence_ids: list[str]
    reason: str

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> "ClaimJudgment":
        verdict = str(value["verdict"]).upper()
        if verdict not in {"SUPPORTED", "UNSUPPORTED", "NOT_FACTUAL"}:
            raise ValueError(f"invalid verdict: {verdict}")
        return cls(
            claim=str(value["claim"]),
            verdict=verdict,  # type: ignore[arg-type]
            evidence_ids=[str(item) for item in value.get("evidence_ids", [])],
            reason=str(value.get("reason", "")),
        )


@dataclass(frozen=True)
class JudgmentSet:
    case_id: str
    system: Literal["baseline", "insight"]
    run_id: int
    claims: list[ClaimJudgment]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> "JudgmentSet":
        return cls(
            case_id=str(value["case_id"]),
            system=value["system"],
            run_id=int(value["run_id"]),
            claims=[ClaimJudgment.from_dict(item) for item in value["claims"]],
        )
