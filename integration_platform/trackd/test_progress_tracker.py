import unittest

from progress_tracker import table


class ProgressTrackerTests(unittest.TestCase):
    def setUp(self):
        self.rows = table()

    def test_covers_all_38_events(self):
        self.assertEqual(len(self.rows), 38)

    def test_no_new_analysis_fabricated(self):
        """Nothing in this repository state has actually started the new
        independent re-analysis; the tracker must say so truthfully."""
        for r in self.rows:
            self.assertEqual(r['new_independent_reanalysis_status'], 'NOT_STARTED')

    def test_expected_new_path_is_under_chatgpt_not_legacy_cases(self):
        for r in self.rows:
            self.assertTrue(r['new_independent_reanalysis_expected_path'].startswith('chatgpt/cases/'))
            self.assertIn('/v1/review.json', r['new_independent_reanalysis_expected_path'])

    def test_gemini_claude_always_complete(self):
        for r in self.rows:
            self.assertTrue(r['gemini_complete'])
            self.assertTrue(r['claude_complete'])

    def test_chatgpt_legacy_counts_sum_to_40(self):
        for r in self.rows:
            self.assertEqual(r['chatgpt_legacy_individually_reviewed'] + r['chatgpt_legacy_pending'], 40)

    def test_totals_match_known_track_c1_figures(self):
        self.assertEqual(sum(r['chatgpt_legacy_individually_reviewed'] for r in self.rows), 297)
        self.assertEqual(sum(r['chatgpt_legacy_pending'] for r in self.rows), 1223)


if __name__ == '__main__':
    unittest.main()
