"""Regression test for the E2D GEMINI 351-set / pdf-consistency partition
cross-check. Runs against the real pinned corpus."""
import json
import unittest
from pathlib import Path

from r5_e2d_gemini_crosscheck import run

REPO_ROOT = Path(__file__).resolve().parents[2]
MANIFEST_PATH = REPO_ROOT / 'integration_platform/acceptance/c10_pre_r5/RAW_JSON_REPLAY_MANIFEST_V1.json'


class CrosscheckTests(unittest.TestCase):
    def setUp(self):
        manifest = json.loads(MANIFEST_PATH.read_text(encoding='utf-8'))
        self.result = run(REPO_ROOT, manifest)

    def test_partition_is_clean(self):
        self.assertTrue(self.result['no_double_counting'])
        self.assertTrue(self.result['no_unclassified_reference'])
        self.assertEqual(self.result['partitioned_total'], 351)

    def test_bucket_counts_match_e2c_breakdown(self):
        self.assertEqual(self.result['partition_bucket_counts'],
                          {'UNVERIFIABLE': 227, 'MATCH': 78, 'NOT_DECLARED': 46})

    def test_zero_genuine_self_inconsistency_anywhere_in_gemini_corpus(self):
        self.assertEqual(self.result['corpus_wide_gemini_mismatch_or_ambiguous_count'], 0)
        self.assertEqual(self.result['corpus_wide_gemini_mismatch_or_ambiguous_keys'], [])


if __name__ == '__main__':
    unittest.main()
