"""Regression test for the E2C 8-queue review-package overlay generator."""
import json
import unittest
from pathlib import Path

from r5_gemini_review_package_v2 import build, AFFECTED_QUEUES

REPO_ROOT = Path(__file__).resolve().parents[2]
MANIFEST_PATH = REPO_ROOT / 'integration_platform/acceptance/c10_pre_r5/RAW_JSON_REPLAY_MANIFEST_V1.json'


class ReviewPackageV2Tests(unittest.TestCase):
    def setUp(self):
        manifest = json.loads(MANIFEST_PATH.read_text(encoding='utf-8'))
        self.result = build(REPO_ROOT, manifest)

    def test_scope_and_counts(self):
        self.assertEqual(set(self.result['affected_queues']), set(AFFECTED_QUEUES))
        self.assertEqual(self.result['total_records'], 170)
        self.assertEqual(self.result['total_resolved_under_current_adapter'], 124)
        self.assertEqual(self.result['total_still_flagged'], 46)

    def test_original_v1_fields_preserved_unchanged(self):
        for rec in self.result['records']:
            self.assertIsNone(rec['decision'])
            self.assertFalse(rec['semantic_verified'])
            self.assertFalse(rec['eligible'])
            self.assertIn('route', rec)
            self.assertIn('reason', rec)

    def test_no_approval_flags_set(self):
        for key in ('approved', 'can_ship', 'actual_data_import', 'eligible'):
            self.assertFalse(self.result[key])


if __name__ == '__main__':
    unittest.main()
