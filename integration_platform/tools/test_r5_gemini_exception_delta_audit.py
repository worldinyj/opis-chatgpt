"""Regression test pinning the C10-PRE-R5-E2C reference-level reconciliation
of the 351 pinned GEMINI exception records against the actual adapter run.
Runs against the real pinned corpus -- not a fixture."""
import json
import unittest
from pathlib import Path

from r5_gemini_exception_delta_audit import run

REPO_ROOT = Path(__file__).resolve().parents[2]
MANIFEST_PATH = REPO_ROOT / 'integration_platform/acceptance/c10_pre_r5/RAW_JSON_REPLAY_MANIFEST_V1.json'


class DeltaAuditTests(unittest.TestCase):
    def setUp(self):
        manifest = json.loads(MANIFEST_PATH.read_text(encoding='utf-8'))
        self.result = run(REPO_ROOT, manifest)

    def test_totals(self):
        self.assertEqual(self.result['total_old_exception_records'], 351)
        self.assertEqual(self.result['total_resolved'], 124)
        self.assertEqual(self.result['total_still_exception_from_old_set'], 227)
        self.assertEqual(self.result['total_still_exception_actual'], 227)

    def test_set_math_consistent_and_no_new_exceptions_appeared(self):
        self.assertEqual(self.result['newly_appeared_exceptions_not_in_old_351'], [])
        self.assertTrue(self.result['set_math_consistent'])
        self.assertEqual(self.result['net_decrease'], 124)

    def test_every_resolved_row_has_no_genuine_numeric_issue(self):
        rows = [r for r in self.result['rows'] if r['resolved_under_current_adapter']]
        self.assertEqual(len(rows), 124)
        self.assertTrue(all(r['genuine_numeric_issue_in_old_data'] is False for r in rows))
        self.assertTrue(all(r['reason'] == 'ADAPTER_SCOPE_NARROWER_PDF_PAGES_SELF_CONSISTENCY_NOT_CHECKED' for r in rows))

    def test_no_unexpected_reasons(self):
        reasons = {r['reason'] for r in self.result['rows']}
        self.assertEqual(reasons, {
            'ADAPTER_SCOPE_NARROWER_PDF_PAGES_SELF_CONSISTENCY_NOT_CHECKED',
            'STILL_STRUCTURALLY_UNRESOLVED_CONSISTENT',
        })

    def test_all_old_shard_rows_verified_against_live_source_bytes(self):
        self.assertEqual(self.result['source_bytes_mismatches'], [])
        self.assertTrue(all(r['source_bytes_verified'] for r in self.result['rows']))

    def test_old_status_breakdown_of_resolved_rows(self):
        from collections import Counter
        resolved = [r for r in self.result['rows'] if r['resolved_under_current_adapter']]
        self.assertEqual(Counter(r['old_status'] for r in resolved),
                          Counter({'NUMERIC_CANDIDATE_CONFLICT': 78, 'PHYSICAL_PAGE_NOT_DECLARED': 46}))


if __name__ == '__main__':
    unittest.main()
