"""Regression test for the R5-D vs E2B exception reconciliation audit.
Runs against the real pinned corpus; pins the finding so a future change to
the neutral census, supplement, or adapter logic cannot silently change the
reconciliation conclusion without this test failing."""
import json
import unittest
from pathlib import Path

from r5_raw_replay_exception_audit import reconcile

REPO_ROOT = Path(__file__).resolve().parents[2]
MANIFEST_PATH = REPO_ROOT / 'integration_platform/acceptance/c10_pre_r5/RAW_JSON_REPLAY_MANIFEST_V1.json'


class ReconciliationTests(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads(MANIFEST_PATH.read_text(encoding='utf-8'))
        self.result = reconcile(REPO_ROOT, self.manifest)

    def test_chatgpt_matches_prior_exactly(self):
        self.assertEqual(self.result['actual_exceptions_by_model']['CHATGPT'],
                          self.result['prior_exceptions_by_model']['CHATGPT'])

    def test_gemini_diverges_from_prior(self):
        actual = self.result['actual_exceptions_by_model']['GEMINI']
        prior = self.result['prior_exceptions_by_model']['GEMINI']
        self.assertEqual(prior, 351)
        self.assertEqual(actual, 227)
        self.assertNotEqual(actual, prior)

    def test_totals_coincide_despite_different_composition(self):
        self.assertEqual(self.result['actual_total'], self.result['prior_total'])

    def test_all_mismatches_are_gemini(self):
        self.assertTrue(self.result['mismatches'])
        self.assertTrue(all(m['model'] == 'GEMINI' for m in self.result['mismatches']))

    def test_mismatch_count(self):
        self.assertEqual(self.result['mismatched_queue_count'], 8)


if __name__ == '__main__':
    unittest.main()
