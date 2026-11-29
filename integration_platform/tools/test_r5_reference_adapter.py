import copy
import unittest
from r5_reference_adapter import adapt, resolve_model


class AdapterTests(unittest.TestCase):
    def setUp(self):
        self.base = dict(queue_id='Q', event_id='E', source_sha256='a'*64, physical_pages=2, page_labels=[dict(physical_page=i, printed_page=None, method='NONE') for i in (1, 2)])
        self.supp = dict(self.base, patches=[], duplicate_section_observations=[])
        self.review = dict(queue_id='Q', event_id='E', source=dict(sha256=None), facts=[dict(id='F', source_refs=[dict(section='summary', printed_pages=[1], pdf_pages=[])])], attributes=[])
        self.row = dict(queue_id='Q', source_sha256='a'*64, owner_kind='FACT', owner_id='F', ref_index=0, original_section='summary', original_printed_pages=[1], locator_candidate_pages=[1], status='LEGACY_PHYSICAL_ORDINAL_CANDIDATE', decision=None, eligible=False, semantic_verified=False)
        self.chat = dict(queue_id='Q', event_id='E', provenance=dict(source_sha256='a'*64), entries=[dict(code=str(i), evidence=dict(source_refs=[dict(section='summary', printed_pages=[1], pdf_pages=[1])])) for i in range(40)])

    def run_overlay(self, rows=None, model='CLAUDE'):
        return resolve_model(model, self.base, self.supp, self.review, [self.row] if rows is None else rows)

    def test_chat_adapter(self):
        result = resolve_model('CHATGPT', self.base, self.supp, self.chat)
        self.assertEqual(len(result['refs']), 40)
        self.assertEqual(result['refs'][0]['original_pdf_pages'], [1])
    def test_gemini_adapter(self): self.assertEqual(len(self.run_overlay([], 'GEMINI')['refs']), 1)
    def test_overlay_readonly(self):
        original = copy.deepcopy((self.base, self.supp, self.review, self.row))
        result = self.run_overlay()
        self.assertEqual(original, (self.base, self.supp, self.review, self.row))
        self.assertEqual(result['refs'][0]['manual_locator_candidate']['locator_candidate_pages'], [1])
        self.assertEqual(result['refs'][0]['proposed_pdf_pages'], [])
        self.assertFalse(result['eligible'])
    def test_duplicate_overlay(self):
        with self.assertRaises(ValueError): self.run_overlay([self.row, self.row])
    def test_wrong_model(self):
        with self.assertRaises(ValueError): self.run_overlay(model='GEMINI')
    def test_wrong_hash(self):
        self.row['source_sha256'] = 'b'*64
        with self.assertRaises(ValueError): self.run_overlay()
    def test_wrong_section(self):
        self.row['original_section'] = 'other'
        with self.assertRaises(ValueError): self.run_overlay()
    def test_out_of_range(self):
        self.row['locator_candidate_pages'] = [3]
        with self.assertRaises(ValueError): self.run_overlay()
    def test_decision_rejected(self):
        self.row['decision'] = 'ELIGIBLE'
        with self.assertRaises(ValueError): self.run_overlay()
    def test_unknown_model(self):
        with self.assertRaises(ValueError): adapt('OTHER', self.review)
    def test_duplicate_attribute(self):
        self.chat['entries'][1]['code'] = '0'
        with self.assertRaises(ValueError): adapt('CHATGPT', self.chat)
    def test_wrong_original_pages(self):
        self.row['original_printed_pages'] = [2]
        with self.assertRaises(ValueError): self.run_overlay()


if __name__ == '__main__': unittest.main()
