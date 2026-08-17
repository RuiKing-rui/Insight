import unittest

from evaluation.dataset import load_cases


class DatasetTests(unittest.TestCase):
    def test_default_dataset_is_valid_and_nontrivial(self):
        cases = load_cases()
        self.assertGreaterEqual(len(cases), 10)
        self.assertEqual(len(cases), len({case.id for case in cases}))
        self.assertTrue(all(len(case.evidence) >= 2 for case in cases))


if __name__ == "__main__":
    unittest.main()
