"""Regression test pinning the full-corpus pdf_pages self-consistency
result across all 114 cases / 4,635 references. Runs against the real
pinned corpus, not a fixture -- this IS the "실제 실행" record for E2D
step 7."""
import json
import unittest
from pathlib import Path

from r5_pdf_consistency_corpus_run import run

REPO_ROOT = Path(__file__).resolve().parents[2]
MANIFEST_PATH = REPO_ROOT / 'integration_platform/acceptance/c10_pre_r5/RAW_JSON_REPLAY_MANIFEST_V1.json'


class CorpusRunTests(unittest.TestCase):
    def setUp(self):
        manifest = json.loads(MANIFEST_PATH.read_text(encoding='utf-8'))
        self.result = run(REPO_ROOT, manifest)

    def test_covers_all_references(self):
        self.assertEqual(self.result['total_refs'], 4635)
        self.assertEqual(len(self.result['refs']), 4635)

    def test_overall_counts(self):
        self.assertEqual(self.result['pdf_consistency_counts'],
                          {'MATCH': 2025, 'UNVERIFIABLE': 431, 'NOT_DECLARED': 2179})

    def test_zero_mismatch_or_ambiguous_anywhere(self):
        counts = self.result['pdf_consistency_counts']
        self.assertEqual(counts.get('MISMATCH', 0), 0)
        self.assertEqual(counts.get('AMBIGUOUS', 0), 0)

    def test_per_model_counts(self):
        by_model = self.result['pdf_consistency_counts_by_model']
        self.assertEqual(by_model['CHATGPT'], {'MATCH': 445, 'UNVERIFIABLE': 80})
        self.assertEqual(by_model['GEMINI'], {'MATCH': 1580, 'UNVERIFIABLE': 227, 'NOT_DECLARED': 46})
        self.assertEqual(by_model['CLAUDE'], {'NOT_DECLARED': 2133, 'UNVERIFIABLE': 124})

    def test_no_approval_flags(self):
        for k in ('approved', 'eligible', 'can_ship', 'actual_data_import'):
            self.assertFalse(self.result[k])


if __name__ == '__main__':
    unittest.main()
