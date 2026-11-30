import copy
import json
import unittest
from pathlib import Path

from schema_compatibility_check import check, REPO_ROOT


class SchemaCompatibilityCheckTests(unittest.TestCase):
    def setUp(self):
        real_path = REPO_ROOT / 'gemini/cases/2025/250112W2/v1/review.json'
        self.real_doc = json.loads(real_path.read_text(encoding='utf-8'))

    def test_real_gemini_document_is_valid(self):
        result = check(self.real_doc)
        self.assertTrue(result['valid'], result['errors'])
        self.assertEqual(result['errors'], [])

    def test_real_claude_document_is_valid(self):
        path = REPO_ROOT / 'claude/cases/2022/220908SW2/v1/review.json'
        doc = json.loads(path.read_text(encoding='utf-8'))
        result = check(doc)
        self.assertTrue(result['valid'], result['errors'])

    def test_chatgpt_provider_now_accepted(self):
        """Confirms the schema was actually extended, not just untouched."""
        doc = copy.deepcopy(self.real_doc)
        doc['model']['provider'] = 'CHATGPT'
        result = check(doc)
        self.assertNotIn('provider', ' '.join(result['errors']))

    def test_chatgpt_fact_ids_accepted(self):
        """ChatGPT facts must use CHATGPT-Fxx IDs and pass the shared schema."""
        doc = copy.deepcopy(self.real_doc)
        doc['model']['provider'] = 'CHATGPT'
        id_map = {}
        for index, fact in enumerate(doc['facts'], start=1):
            old_id = fact['id']
            new_id = f'CHATGPT-F{index:02d}'
            id_map[old_id] = new_id
            fact['id'] = new_id
        self.assertTrue(doc['facts'], 'fixture must contain at least one fact')
        for attribute in doc['attributes']:
            attribute['fact_ids'] = [id_map.get(fid, fid) for fid in attribute['fact_ids']]
        result = check(doc)
        self.assertTrue(result['valid'], result['errors'])

    def test_approved_true_is_rejected(self):
        doc = copy.deepcopy(self.real_doc)
        doc['approved'] = True
        result = check(doc)
        self.assertFalse(result['valid'])
        self.assertTrue(any('approved' in e for e in result['errors']))

    def test_can_ship_true_is_rejected(self):
        doc = copy.deepcopy(self.real_doc)
        doc['can_ship'] = True
        self.assertFalse(check(doc)['valid'])

    def test_wrong_role_letter_is_rejected(self):
        doc = copy.deepcopy(self.real_doc)
        doc['attributes'][0]['role'] = 'X'
        self.assertFalse(check(doc)['valid'])

    def test_missing_attribute_is_rejected(self):
        doc = copy.deepcopy(self.real_doc)
        doc['attributes'] = doc['attributes'][:39]
        self.assertFalse(check(doc)['valid'])

    def test_duplicate_attribute_code_is_rejected(self):
        doc = copy.deepcopy(self.real_doc)
        doc['attributes'][1]['code'] = doc['attributes'][0]['code']
        self.assertFalse(check(doc)['valid'])

    def test_unknown_queue_id_is_rejected(self):
        doc = copy.deepcopy(self.real_doc)
        doc['queue_id'] = 'ROOT-999'
        result = check(doc)
        self.assertFalse(result['valid'])
        self.assertTrue(any('not one of the 38 known real events' in e for e in result['errors']))

    def test_unknown_top_level_key_is_rejected(self):
        doc = copy.deepcopy(self.real_doc)
        doc['extra_unexpected_field'] = True
        self.assertFalse(check(doc)['valid'])

    def test_empty_document_reports_all_required_missing(self):
        result = check({})
        self.assertFalse(result['valid'])
        self.assertGreater(len(result['errors']), 5)


if __name__ == '__main__':
    unittest.main()
