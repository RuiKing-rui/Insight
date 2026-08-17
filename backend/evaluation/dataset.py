from __future__ import annotations

from pathlib import Path

from evaluation.io_utils import read_jsonl
from evaluation.schemas import EvaluationCase


DEFAULT_DATASET = Path(__file__).parent / "data" / "grounding_cases.jsonl"


def load_cases(path: Path = DEFAULT_DATASET) -> list[EvaluationCase]:
    cases = [EvaluationCase.from_dict(row) for row in read_jsonl(path)]
    ids = [case.id for case in cases]
    if not cases:
        raise ValueError(f"dataset is empty: {path}")
    if len(ids) != len(set(ids)):
        raise ValueError(f"dataset contains duplicate case ids: {path}")
    return cases
