import unittest

from evaluation.judge import parse_judgment
from evaluation.schemas import Evidence, SystemRun


def sample_run() -> SystemRun:
    return SystemRun(
        case_id="case",
        system="baseline",
        run_id=1,
        query="question",
        evidence=[Evidence(id="E1", title="source", content="fact")],
        report="report",
        review_iterations=0,
        final_review_status="NOT_REVIEWED",
        duration_seconds=0,
    )


class JudgeParserTests(unittest.TestCase):
    def test_parses_fenced_json(self):
        raw = '```json\n{"claims":[{"claim":"fact","verdict":"SUPPORTED","evidence_ids":["E1"],"reason":"direct"}]}\n```'
        result = parse_judgment(raw, sample_run())
        self.assertEqual(result.claims[0].verdict, "SUPPORTED")

    def test_rejects_unknown_evidence_id(self):
        raw = '{"claims":[{"claim":"fact","verdict":"SUPPORTED","evidence_ids":["E9"],"reason":"bad"}]}'
        with self.assertRaises(ValueError):
            parse_judgment(raw, sample_run())

    def test_rejects_supported_claim_without_citation(self):
        raw = '{"claims":[{"claim":"fact","verdict":"SUPPORTED","evidence_ids":[],"reason":"bad"}]}'
        with self.assertRaises(ValueError):
            parse_judgment(raw, sample_run())


if __name__ == "__main__":
    unittest.main()
