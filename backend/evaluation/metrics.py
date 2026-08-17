from __future__ import annotations

import random
from collections import defaultdict
from statistics import mean
from typing import Any

from evaluation.schemas import JudgmentSet, SystemRun


def _run_counts(judgment: JudgmentSet) -> dict[str, int | float | None]:
    supported = sum(claim.verdict == "SUPPORTED" for claim in judgment.claims)
    unsupported = sum(claim.verdict == "UNSUPPORTED" for claim in judgment.claims)
    not_factual = sum(claim.verdict == "NOT_FACTUAL" for claim in judgment.claims)
    factual = supported + unsupported
    return {
        "supported": supported,
        "unsupported": unsupported,
        "not_factual": not_factual,
        "factual": factual,
        "ucr": unsupported / factual if factual else None,
    }


def _percentile(values: list[float], quantile: float) -> float:
    ordered = sorted(values)
    position = (len(ordered) - 1) * quantile
    lower = int(position)
    upper = min(lower + 1, len(ordered) - 1)
    fraction = position - lower
    return ordered[lower] * (1 - fraction) + ordered[upper] * fraction


def paired_bootstrap_ci(
    deltas: list[float], samples: int = 10_000, seed: int = 20260815
) -> list[float] | None:
    if not deltas:
        return None
    rng = random.Random(seed)
    estimates = [
        mean(rng.choice(deltas) for _ in range(len(deltas))) for _ in range(samples)
    ]
    return [_percentile(estimates, 0.025), _percentile(estimates, 0.975)]


def calculate_metrics(
    judgments: list[JudgmentSet], runs: list[SystemRun] | None = None
) -> dict[str, Any]:
    rows: list[dict[str, Any]] = []
    for judgment in judgments:
        counts = _run_counts(judgment)
        rows.append(
            {
                "case_id": judgment.case_id,
                "system": judgment.system,
                "run_id": judgment.run_id,
                **counts,
            }
        )

    systems: dict[str, dict[str, Any]] = {}
    for system in ("baseline", "insight"):
        selected = [row for row in rows if row["system"] == system]
        supported = sum(int(row["supported"]) for row in selected)
        unsupported = sum(int(row["unsupported"]) for row in selected)
        factual = supported + unsupported
        valid_ucrs = [float(row["ucr"]) for row in selected if row["ucr"] is not None]
        systems[system] = {
            "reports": len(selected),
            "supported_claims": supported,
            "unsupported_claims": unsupported,
            "factual_claims": factual,
            "micro_ucr": unsupported / factual if factual else None,
            "macro_ucr": mean(valid_ucrs) if valid_ucrs else None,
        }

    keyed: dict[tuple[str, int], dict[str, float]] = defaultdict(dict)
    for row in rows:
        if row["ucr"] is not None:
            keyed[(str(row["case_id"]), int(row["run_id"]))][str(row["system"])] = float(row["ucr"])
    paired_by_case: dict[str, list[float]] = defaultdict(list)
    paired_reports = 0
    for (case_id, _run_id), pair in keyed.items():
        if "baseline" in pair and "insight" in pair:
            paired_by_case[case_id].append(pair["baseline"] - pair["insight"])
            paired_reports += 1
    # Repeats of one case are averaged before bootstrapping, so repeated stochastic
    # generations are not incorrectly treated as independent benchmark questions.
    paired_case_deltas = [mean(values) for values in paired_by_case.values()]

    baseline_ucr = systems["baseline"]["micro_ucr"]
    insight_ucr = systems["insight"]["micro_ucr"]
    absolute_drop = (
        baseline_ucr - insight_ucr
        if baseline_ucr is not None and insight_ucr is not None
        else None
    )
    relative_drop = (
        absolute_drop / baseline_ucr
        if absolute_drop is not None and baseline_ucr not in (None, 0)
        else None
    )

    result: dict[str, Any] = {
        "metric_definition": "unsupported / (supported + unsupported)",
        "systems": systems,
        "comparison": {
            "paired_reports": paired_reports,
            "paired_cases": len(paired_case_deltas),
            "absolute_drop": absolute_drop,
            "relative_drop": relative_drop,
            "paired_macro_drop": mean(paired_case_deltas) if paired_case_deltas else None,
            "paired_macro_drop_95_ci": paired_bootstrap_ci(paired_case_deltas),
        },
        "per_report": rows,
    }

    if runs:
        by_system: dict[str, list[SystemRun]] = defaultdict(list)
        for run in runs:
            by_system[run.system].append(run)
        judgment_lookup = {
            (row["case_id"], row["system"], row["run_id"]): row for row in rows
        }
        operations = {}
        for system, selected in by_system.items():
            if not selected:
                continue
            passed = [item for item in selected if item.final_review_status == "PASS"]
            passed_with_unsupported = sum(
                int(
                    judgment_lookup.get((item.case_id, item.system, item.run_id), {}).get(
                        "unsupported", 0
                    )
                    > 0
                )
                for item in passed
            )
            operations[system] = {
                "mean_duration_seconds": mean(item.duration_seconds for item in selected),
                "mean_review_iterations": mean(item.review_iterations for item in selected),
                "final_failures": sum(item.final_review_status == "FAIL" for item in selected),
                "passed_reports": len(passed),
                "passed_reports_with_unsupported_claims": passed_with_unsupported,
                "passed_report_unsupported_rate": (
                    passed_with_unsupported / len(passed) if passed else None
                ),
            }
        result["operations"] = operations
    return result
