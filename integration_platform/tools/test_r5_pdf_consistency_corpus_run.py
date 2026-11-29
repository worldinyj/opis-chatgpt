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

    def test_match_quality_breakdown(self):
        from collections import Counter
        matches = [r for r in self.result['refs'] if r['pdf_consistency']['status'] == 'MATCH']
        self.assertEqual(Counter(r['pdf_consistency']['match_quality'] for r in matches),
                          Counter({'EXACT_MATCH': 1947, 'SUPERSET_MATCH': 78}))

    def test_broad_citation_candidates_corpus_wide(self):
        """Exactly one reference corpus-wide crosses the broad-citation
        threshold; pin its identity so a logic change is noticed, not
        silently absorbed."""
        broad = [r for r in self.result['refs'] if r['pdf_consistency']['broad_citation_candidate']]
        self.assertEqual(len(broad), 1)
        r = broad[0]
        self.assertEqual((r['model'], r['queue_id'], r['owner_kind'], r['owner_id'], r['ref_index']),
                          ('GEMINI', 'ROOT-001', 'FACT', 'GEMINI-F01', 0))
        self.assertEqual(r['pdf_consistency']['status'], 'MATCH')

    def test_per_model_counts(self):
        by_model = self.result['pdf_consistency_counts_by_model']
        self.assertEqual(by_model['CHATGPT'], {'MATCH': 445, 'UNVERIFIABLE': 80})
        self.assertEqual(by_model['GEMINI'], {'MATCH': 1580, 'UNVERIFIABLE': 227, 'NOT_DECLARED': 46})
        self.assertEqual(by_model['CLAUDE'], {'NOT_DECLARED': 2133, 'UNVERIFIABLE': 124})

    def test_no_approval_flags(self):
        for k in ('approved', 'eligible', 'can_ship', 'actual_data_import'):
            self.assertFalse(self.result[k])

    def test_claude_not_declared_and_unverifiable_are_not_treated_as_verified(self):
        """Claude never populates pdf_pages (2133 NOT_DECLARED) and its 124
        structural exceptions are UNVERIFIABLE. Neither bucket carries any
        semantic_verified/eligible claim -- this test fails loudly if that
        invariant is ever violated by a future change."""
        claude_refs = [r for r in self.result['refs'] if r['model'] == 'CLAUDE']
        self.assertEqual(len(claude_refs), 2257)
        for r in claude_refs:
            self.assertIn(r['pdf_consistency']['status'], ('NOT_DECLARED', 'UNVERIFIABLE'))
            self.assertFalse(r.get('semantic_verified', False))
            self.assertFalse(r.get('eligible', False))

    def test_full_4635_accounting_no_omission(self):
        """Every reference has exactly one pdf_consistency status; the sum
        across all statuses must equal the total reference count with no
        reference left unclassified."""
        counts = self.result['pdf_consistency_counts']
        self.assertEqual(sum(counts.values()), 4635)
        for r in self.result['refs']:
            self.assertIn(r['pdf_consistency']['status'], (
                'MATCH', 'MISMATCH', 'AMBIGUOUS', 'NOT_DECLARED', 'NOT_APPLICABLE', 'UNVERIFIABLE'))


if __name__ == '__main__':
    unittest.main()
