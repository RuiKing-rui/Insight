from __future__ import annotations

import time
from collections.abc import Callable
from typing import Any

from evaluation.schemas import EvaluationCase, SystemRun


Node = Callable[[dict[str, Any]], dict[str, Any]]
MAX_REVIEW_ITERATIONS = 3


def format_evidence(case: EvaluationCase) -> str:
    blocks = []
    for item in case.evidence:
        blocks.append(
            f"[{item.id}] {item.title}\n"
            f"来源类型: {item.source}\n"
            f"内容: {item.content}"
        )
    return "\n\n".join(blocks)


def _production_nodes() -> tuple[Node, Node]:
    # Lazy imports keep report-only evaluation fully offline and independent of app deps.
    from app.graph.nodes.reviewer import review_node
    from app.graph.nodes.writer import write_node

    return write_node, review_node


def run_baseline(
    case: EvaluationCase,
    run_id: int,
    writer: Node | None = None,
) -> SystemRun:
    if writer is None:
        writer, _ = _production_nodes()
    state: dict[str, Any] = {
        "query": case.query,
        "search_results": [format_evidence(case)],
        "critique": "",
        "revision_number": 0,
        "search_mode": "fixture",
    }
    started = time.perf_counter()
    state.update(writer(state))
    duration = time.perf_counter() - started
    return SystemRun(
        case_id=case.id,
        system="baseline",
        run_id=run_id,
        query=case.query,
        evidence=case.evidence,
        report=str(state["final_report"]),
        review_iterations=0,
        final_review_status="NOT_REVIEWED",
        duration_seconds=duration,
    )


def run_insight(
    case: EvaluationCase,
    run_id: int,
    writer: Node | None = None,
    reviewer: Node | None = None,
    max_reviews: int = MAX_REVIEW_ITERATIONS,
) -> SystemRun:
    if writer is None or reviewer is None:
        production_writer, production_reviewer = _production_nodes()
        writer = writer or production_writer
        reviewer = reviewer or production_reviewer

    state: dict[str, Any] = {
        "query": case.query,
        "search_results": [format_evidence(case)],
        "critique": "",
        "revision_number": 0,
        "search_mode": "fixture",
    }
    started = time.perf_counter()
    reviews = 0
    while True:
        state.update(writer(state))
        state.update(reviewer(state))
        reviews += 1
        # Mirrors graph.should_continue: stop on non-FAIL or after the third review.
        if state.get("review_status", "PASS") != "FAIL" or reviews >= max_reviews:
            break
    duration = time.perf_counter() - started
    return SystemRun(
        case_id=case.id,
        system="insight",
        run_id=run_id,
        query=case.query,
        evidence=case.evidence,
        report=str(state["final_report"]),
        review_iterations=reviews,
        final_review_status=str(state.get("review_status", "UNKNOWN")),
        duration_seconds=duration,
    )
