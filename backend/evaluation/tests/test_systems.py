import unittest

from evaluation.schemas import EvaluationCase, Evidence
from evaluation.systems import run_baseline, run_insight


CASE = EvaluationCase(
    id="case",
    query="question",
    evidence=[Evidence(id="E1", title="title", content="fact")],
    tags=[],
)


class SystemAdapterTests(unittest.TestCase):
    def test_baseline_writes_exactly_once(self):
        calls = []

        def writer(state):
            calls.append(state.copy())
            return {"final_report": "answer"}

        result = run_baseline(CASE, 1, writer=writer)
        self.assertEqual(len(calls), 1)
        self.assertEqual(result.review_iterations, 0)

    def test_insight_revises_after_fail(self):
        writes = []
        reviews = []

        def writer(state):
            writes.append(state.get("critique", ""))
            return {"final_report": f"answer-{len(writes)}"}

        def reviewer(state):
            reviews.append(state["final_report"])
            if len(reviews) == 1:
                return {"review_status": "FAIL", "critique": "fix", "revision_number": 1}
            return {"review_status": "PASS", "critique": "", "revision_number": 2}

        result = run_insight(CASE, 1, writer=writer, reviewer=reviewer)
        self.assertEqual(writes, ["", "fix"])
        self.assertEqual(result.report, "answer-2")
        self.assertEqual(result.review_iterations, 2)
        self.assertEqual(result.final_review_status, "PASS")

    def test_insight_stops_after_three_failed_reviews(self):
        def writer(state):
            return {"final_report": "answer"}

        def reviewer(state):
            number = state.get("revision_number", 0) + 1
            return {"review_status": "FAIL", "critique": "fix", "revision_number": number}

        result = run_insight(CASE, 1, writer=writer, reviewer=reviewer)
        self.assertEqual(result.review_iterations, 3)
        self.assertEqual(result.final_review_status, "FAIL")


if __name__ == "__main__":
    unittest.main()
