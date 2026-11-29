import copy
import unittest
from r5_page_resolver import build_index, resolve_reference, resolve_review


class ResolverTests(unittest.TestCase):
    def setUp(self):
        identity = dict(queue_id='ROOT-X', event_id='EVENT-X', source_sha256='a'*64, physical_pages=5)
        self.base = dict(identity, page_labels=[dict(physical_page=i, printed_page=v, method='TEXT') for i, v in enumerate([1, 1, 2, None, None], 1)])
        self.patch = dict(identity, patches=[dict(physical_page=4, scheme='REPORT_NUMERIC_FOOTER', printed_page=4, method='VISUAL'), dict(physical_page=5, scheme='LEGACY_FORM_FRACTION', printed_page=None, form_page=3, form_total=5, label_raw='(3/5)')], duplicate_section_observations=[dict(physical_page=1, printed_page=1, section='COVER'), dict(physical_page=2, printed_page=1, section='SUMMARY')])
        self.review = dict(queue_id='ROOT-X', event_id='EVENT-X', source=dict(sha256=None, pdf_page_count=None), facts=[dict(id='F1', source_refs=[dict(printed_pages=[2], pdf_pages=[])])], attributes=[])

    def resolve(self, pages):
        return resolve_reference(build_index(self.base, self.patch), dict(printed_pages=pages, pdf_pages=[]))

    def test_unique(self): self.assertEqual(self.resolve([2, 4])['proposed_pdf_pages'], [3, 4])
    def test_duplicate(self): self.assertEqual(self.resolve([1])['items'][0]['status'], 'AMBIGUOUS_NUMERIC_LABEL')
    def test_mixed_no_partial_proposal(self): self.assertEqual(self.resolve([1, 2])['proposed_pdf_pages'], [])
    def test_form_scope(self): self.assertEqual(self.resolve([3])['items'][0]['status'], 'FORM_SCOPE_REQUIRED')
    def test_no_page(self): self.assertEqual(self.resolve([])['status'], 'NO_PRINTED_PAGE_DECLARED')
    def test_null_preserved(self): self.assertIsNone(self.resolve(None)['original_printed_pages'])
    def test_above_max(self): self.assertEqual(self.resolve([9])['items'][0]['status'], 'ABOVE_OBSERVED_NUMERIC_MAX')
    def test_invalid_boolean(self): self.assertEqual(self.resolve([True])['items'][0]['status'], 'INVALID_PRINTED_LABEL')
    def test_invalid_object(self): self.assertEqual(self.resolve([{}])['items'][0]['status'], 'INVALID_PRINTED_LABEL')
    def test_overlay_collision(self):
        self.patch['patches'][0]['physical_page'] = 1
        with self.assertRaises(ValueError): build_index(self.base, self.patch)
    def test_identity_mismatch(self):
        self.patch['source_sha256'] = 'b'*64
        with self.assertRaises(ValueError): build_index(self.base, self.patch)
    def test_review_hash_mismatch(self):
        self.review['source']['sha256'] = 'b'*64
        with self.assertRaises(ValueError): resolve_review(self.base, self.patch, self.review)
    def test_review_page_mismatch(self):
        self.review['source']['pdf_page_count'] = 6
        with self.assertRaises(ValueError): resolve_review(self.base, self.patch, self.review)
    def test_original_preserved_and_no_approval(self):
        old = copy.deepcopy((self.base, self.patch, self.review))
        result = resolve_review(self.base, self.patch, self.review)
        self.assertEqual(old, (self.base, self.patch, self.review))
        self.assertFalse(result['eligible'])
        self.assertFalse(result['historical_input_verified'])
        self.assertEqual(result['refs'][0]['original_pdf_pages'], [])
    def test_missing_label(self): self.assertEqual(resolve_reference(({2: []}, {}), {'printed_pages':[1]})['items'][0]['status'], 'NUMERIC_LABEL_NOT_OBSERVED')
    def test_no_labels(self): self.assertEqual(resolve_reference(({}, {}), {'printed_pages':[1]})['items'][0]['status'], 'NO_NUMERIC_LABELS_IN_REPORT')


if __name__ == '__main__':
    unittest.main()
