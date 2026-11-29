"""Regression test for the ChatGPT mapping sensitivity simulation. Runs
against the real pinned corpus -- all 1,520 (event, attribute) keys."""
import json
import unittest
from pathlib import Path

from r5_chatgpt_mapping_simulation import run, apply_rule_1_0

REPO_ROOT = Path(__file__).resolve().parents[2]
MANIFEST_PATH = REPO_ROOT / 'integration_platform/acceptance/c10_pre_r5/RAW_JSON_REPLAY_MANIFEST_V1.json'


class RuleUnitTests(unittest.TestCase):
    def test_all_three_selected(self):
        self.assertEqual(apply_rule_1_0(['선정', '선정', '선정']), 'INTERNAL_CONSENSUS_SELECTED')

    def test_zero_to_two_selected_still_expert_review_not_rejected(self):
        self.assertEqual(apply_rule_1_0(['선정', '미선정', '미선정']), 'EXPERT_REVIEW_REQUIRED')
        self.assertEqual(apply_rule_1_0(['미선정', '미선정', '미선정']), 'EXPERT_REVIEW_REQUIRED')

    def test_fewer_than_three_responses_is_pending(self):
        self.assertEqual(apply_rule_1_0(['선정', '선정']), 'PENDING_INPUT')
        self.assertEqual(apply_rule_1_0([]), 'PENDING_INPUT')


class SimulationTests(unittest.TestCase):
    def setUp(self):
        manifest = json.loads(MANIFEST_PATH.read_text(encoding='utf-8'))
        self.result = run(REPO_ROOT, manifest)

    def test_covers_all_1520_keys(self):
        self.assertEqual(self.result['total_keys'], 1520)
        self.assertEqual(len(self.result['rows']), 1520)

    def test_recommended_distribution(self):
        self.assertEqual(self.result['recommended_status_distribution'], {
            'INTERNAL_CONSENSUS_SELECTED': 191, 'PENDING_INPUT': 1223, 'EXPERT_REVIEW_REQUIRED': 106,
        })

    def test_naive_distribution(self):
        self.assertEqual(self.result['naive_status_distribution'], {
            'INTERNAL_CONSENSUS_SELECTED': 191, 'EXPERT_REVIEW_REQUIRED': 1329,
        })

    def test_sensitivity_is_large_and_one_directional(self):
        """All 1,223 legacy-residual keys flip PENDING_INPUT -> EXPERT_REVIEW_REQUIRED
        under the naive mapping -- i.e. the naive mapping would misreport
        1,223 never-individually-reviewed attributes as active expert-review
        backlog. This is the concrete reason the mapping must not be adopted
        unilaterally."""
        self.assertEqual(self.result['keys_changed_between_mappings'], 1223)
        changed = [r for r in self.result['rows'] if r['status_changed_between_mappings']]
        self.assertTrue(all(r['recommended_status'] == 'PENDING_INPUT' for r in changed))
        self.assertTrue(all(r['naive_status'] == 'EXPERT_REVIEW_REQUIRED' for r in changed))
        self.assertTrue(all(not r['chatgpt_individually_reviewed'] for r in changed))

    def test_internal_consensus_selected_count_unaffected_by_mapping_choice(self):
        self.assertEqual(self.result['recommended_status_distribution']['INTERNAL_CONSENSUS_SELECTED'],
                          self.result['naive_status_distribution']['INTERNAL_CONSENSUS_SELECTED'])

    def test_no_letter_result_conflation(self):
        self.assertTrue(self.result['no_letter_result_conflation'])
        self.assertEqual(set(tuple(p) for p in self.result['distinct_letter_result_pairs_observed']),
                          {('A', '판단보류'), ('D', '선정'), ('H', '미선정'), ('I', '선정'), ('N', '미선정'), ('P', '미선정')})

    def test_traceability_fields_present_on_every_row(self):
        for r in self.result['rows']:
            for field in ('queue_id', 'event_id', 'code', 'chatgpt_raw_role'):
                self.assertTrue(r[field])


if __name__ == '__main__':
    unittest.main()
