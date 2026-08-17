import unittest

from evaluation.metrics import calculate_metrics
from evaluation.schemas import ClaimJudgment, JudgmentSet


def claim(verdict: str) -> ClaimJudgment:
    return ClaimJudgment(
        claim="x",
        verdict=verdict,  # type: ignore[arg-type]
        evidence_ids=["E1"] if verdict == "SUPPORTED" else [],
        reason="test",
    )


class MetricTests(unittest.TestCase):
    def test_micro_absolute_and_relative_drop(self):
        judgments = [
            JudgmentSet("a", "baseline", 1, [claim("SUPPORTED"), claim("UNSUPPORTED")]),
            JudgmentSet("a", "insight", 1, [claim("SUPPORTED"), claim("SUPPORTED")]),
        ]
        result = calculate_metrics(judgments)
        self.assertEqual(result["systems"]["baseline"]["micro_ucr"], 0.5)
        self.assertEqual(result["systems"]["insight"]["micro_ucr"], 0.0)
        self.assertEqual(result["comparison"]["absolute_drop"], 0.5)
        self.assertEqual(result["comparison"]["relative_drop"], 1.0)

    def test_not_factual_is_excluded_from_denominator(self):
        judgments = [
            JudgmentSet(
                "a",
                "baseline",
                1,
                [claim("SUPPORTED"), claim("UNSUPPORTED"), claim("NOT_FACTUAL")],
            )
        ]
        result = calculate_metrics(judgments)
        self.assertEqual(result["systems"]["baseline"]["factual_claims"], 2)
        self.assertEqual(result["systems"]["baseline"]["micro_ucr"], 0.5)

    def test_zero_baseline_has_no_relative_drop(self):
        judgments = [
            JudgmentSet("a", "baseline", 1, [claim("SUPPORTED")]),
            JudgmentSet("a", "insight", 1, [claim("SUPPORTED")]),
        ]
        result = calculate_metrics(judgments)
        self.assertIsNone(result["comparison"]["relative_drop"])


if __name__ == "__main__":
    unittest.main()
