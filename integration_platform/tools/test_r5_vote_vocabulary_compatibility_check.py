"""Regression test for the full-corpus (114 submissions, 4,560 attribute
entries) vote-vocabulary compatibility check. Runs against the real
pinned corpus."""
import json
import unittest
from pathlib import Path

from r5_vote_vocabulary_compatibility_check import run

REPO_ROOT = Path(__file__).resolve().parents[2]
MANIFEST_PATH = REPO_ROOT / 'integration_platform/acceptance/c10_pre_r5/RAW_JSON_REPLAY_MANIFEST_V1.json'


class CompatibilityCheckTests(unittest.TestCase):
    def setUp(self):
        manifest = json.loads(MANIFEST_PATH.read_text(encoding='utf-8'))
        self.result = run(REPO_ROOT, manifest)

    def test_covers_all_4560_attribute_entries(self):
        self.assertEqual(self.result['total_attribute_entries'], 4560)
        self.assertEqual(self.result['chatgpt_entries'], 1520)
        self.assertEqual(self.result['gemini_claude_entries'], 3040)

    def test_gemini_claude_fully_native_zero_exceptions(self):
        self.assertTrue(self.result['gemini_claude_fully_native'])
        self.assertEqual(self.result['gemini_claude_unknown_role_count'], 0)
        self.assertEqual(self.result['gemini_claude_native_vocabulary_mismatch_count'], 0)

    def test_chatgpt_fully_translatable_zero_unknown(self):
        self.assertTrue(self.result['chatgpt_fully_translatable_under_draft_mapping'])
        self.assertEqual(self.result['chatgpt_unknown_role_count'], 0)

    def test_chatgpt_role_counts_sum_to_1520(self):
        self.assertEqual(sum(self.result['chatgpt_role_counts'].values()), 1520)

    def test_translated_vote_counts_sum_to_1520(self):
        self.assertEqual(sum(self.result['chatgpt_draft_translated_vote_counts'].values()), 1520)

    def test_individually_reviewed_vs_legacy_residual_split(self):
        """Per docs/ATTRIBUTE_ROLE_NORMALIZATION_V1.md, only 297 of 1,520
        ChatGPT entries (the four CORE_AUTHOR_REVIEW categories) are
        actual individual re-adjudications; the rest (1,223) are an
        explicitly-documented legacy residual bucket, not a vote."""
        self.assertEqual(self.result['chatgpt_individually_reviewed_count'], 297)
        self.assertEqual(self.result['chatgpt_legacy_residual_count'], 1223)

    def test_undetermined_bucket_present_in_translated_counts(self):
        self.assertEqual(self.result['chatgpt_draft_translated_vote_counts'].get('UNDETERMINED_LEGACY_RESIDUAL'), 1223)


if __name__ == '__main__':
    unittest.main()
