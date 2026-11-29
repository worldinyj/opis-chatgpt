import unittest

from r5_pdf_consistency import classify_pdf_consistency, pdf_pages_field_present, resolve_review_with_pdf_consistency
from r5_page_resolver import resolve_review


def unique_ref(physical_pages):
    """Build a synthetic resolve_reference()-shaped ref where every printed
    page resolved uniquely to the given physical pages, in order."""
    items = [dict(printed_page=i + 1, status='UNIQUE_NUMERIC_CANDIDATE',
                  candidates=[dict(physical_page=p, method='TEST', section=None)],
                  form_candidates=[]) for i, p in enumerate(physical_pages)]
    return dict(status='ALL_UNIQUE_CANDIDATES', items=items)


def manual_review_ref():
    return dict(status='MANUAL_REVIEW_REQUIRED', items=[
        dict(printed_page=1, status='AMBIGUOUS_NUMERIC_LABEL',
             candidates=[dict(physical_page=1, method='T', section=None), dict(physical_page=2, method='T', section=None)],
             form_candidates=[]),
    ])


def no_printed_page_ref():
    return dict(status='NO_PRINTED_PAGE_DECLARED', items=[])


class PdfConsistencyTests(unittest.TestCase):
    def test_not_applicable_when_field_absent(self):
        r = classify_pdf_consistency(unique_ref([5]), has_pdf_pages_field=False, pdf_pages_declared=[5])
        self.assertEqual(r['status'], 'NOT_APPLICABLE')

    def test_unverifiable_when_printed_page_ambiguous(self):
        r = classify_pdf_consistency(manual_review_ref(), has_pdf_pages_field=True, pdf_pages_declared=[1])
        self.assertEqual(r['status'], 'UNVERIFIABLE')

    def test_unverifiable_when_no_printed_page_declared(self):
        r = classify_pdf_consistency(no_printed_page_ref(), has_pdf_pages_field=True, pdf_pages_declared=[])
        self.assertEqual(r['status'], 'UNVERIFIABLE')

    def test_not_declared_when_pdf_pages_empty(self):
        r = classify_pdf_consistency(unique_ref([5]), has_pdf_pages_field=True, pdf_pages_declared=[])
        self.assertEqual(r['status'], 'NOT_DECLARED')

    def test_not_declared_when_pdf_pages_null(self):
        r = classify_pdf_consistency(unique_ref([5]), has_pdf_pages_field=True, pdf_pages_declared=None)
        self.assertEqual(r['status'], 'NOT_DECLARED')

    def test_match_when_exact(self):
        r = classify_pdf_consistency(unique_ref([5]), has_pdf_pages_field=True, pdf_pages_declared=[5])
        self.assertEqual(r['status'], 'MATCH')
        self.assertEqual(r['extra_declared_pages'], [])

    def test_match_when_declared_has_extra_pages_superset(self):
        """A model citing an extra preceding summary page is not an error."""
        r = classify_pdf_consistency(unique_ref([5]), has_pdf_pages_field=True, pdf_pages_declared=[3, 5])
        self.assertEqual(r['status'], 'MATCH')
        self.assertEqual(r['extra_declared_pages'], [3])
        self.assertEqual(r['match_quality'], 'SUPERSET_MATCH')
        self.assertEqual(r['extra_page_count'], 1)
        self.assertAlmostEqual(r['extra_page_ratio'], 0.5)

    def test_match_quality_exact_when_no_extra_pages(self):
        r = classify_pdf_consistency(unique_ref([5]), has_pdf_pages_field=True, pdf_pages_declared=[5])
        self.assertEqual(r['match_quality'], 'EXACT_MATCH')
        self.assertEqual(r['extra_page_count'], 0)
        self.assertEqual(r['extra_page_ratio'], 0.0)
        self.assertFalse(r['broad_citation_candidate'])

    def test_broad_citation_candidate_by_ratio(self):
        """3 of the 4 declared pages are extra (ratio 0.75) -> flagged, but
        status stays MATCH, never auto-escalated to an error verdict."""
        r = classify_pdf_consistency(unique_ref([5]), has_pdf_pages_field=True, pdf_pages_declared=[5, 1, 2, 3])
        self.assertEqual(r['status'], 'MATCH')
        self.assertEqual(r['match_quality'], 'SUPERSET_MATCH')
        self.assertTrue(r['broad_citation_candidate'])

    def test_not_broad_citation_candidate_when_extra_is_small_fraction(self):
        """One extra page out of three declared (ratio 1/3, count 1) stays
        below both thresholds -- a single extra context page alongside
        two correctly-resolved pages should not be flagged for review."""
        r = classify_pdf_consistency(unique_ref([5, 6]), has_pdf_pages_field=True, pdf_pages_declared=[3, 5, 6])
        self.assertEqual(r['extra_page_count'], 1)
        self.assertFalse(r['broad_citation_candidate'])

    def test_match_quality_and_extra_metrics_none_outside_match(self):
        for r in (
            classify_pdf_consistency(unique_ref([5]), has_pdf_pages_field=True, pdf_pages_declared=[]),
            classify_pdf_consistency(manual_review_ref(), has_pdf_pages_field=True, pdf_pages_declared=[1]),
            classify_pdf_consistency(unique_ref([5]), has_pdf_pages_field=False, pdf_pages_declared=[5]),
        ):
            self.assertIsNone(r['match_quality'])
            self.assertIsNone(r['extra_page_count'])
            self.assertIsNone(r['extra_page_ratio'])
            self.assertFalse(r['broad_citation_candidate'])

    def test_ambiguous_and_mismatch_also_carry_extra_page_metrics(self):
        amb = classify_pdf_consistency(unique_ref([11, 12]), has_pdf_pages_field=True, pdf_pages_declared=[11, 99])
        self.assertIsNone(amb['match_quality'])
        self.assertEqual(amb['extra_page_count'], 1)
        mis = classify_pdf_consistency(unique_ref([5]), has_pdf_pages_field=True, pdf_pages_declared=[99])
        self.assertIsNone(mis['match_quality'])
        self.assertEqual(mis['extra_page_count'], 1)
        self.assertEqual(mis['extra_page_ratio'], 1.0)

    def test_match_multi_page_exact_regardless_of_order_or_duplicates(self):
        r = classify_pdf_consistency(unique_ref([11, 12]), has_pdf_pages_field=True, pdf_pages_declared=[12, 11, 12])
        self.assertEqual(r['status'], 'MATCH')

    def test_mismatch_when_zero_overlap(self):
        r = classify_pdf_consistency(unique_ref([5]), has_pdf_pages_field=True, pdf_pages_declared=[99])
        self.assertEqual(r['status'], 'MISMATCH')
        self.assertEqual(r['missing_physical_pages'], [5])
        self.assertEqual(r['extra_declared_pages'], [99])

    def test_ambiguous_when_partial_overlap(self):
        r = classify_pdf_consistency(unique_ref([11, 12]), has_pdf_pages_field=True, pdf_pages_declared=[11, 99])
        self.assertEqual(r['status'], 'AMBIGUOUS')
        self.assertEqual(r['missing_physical_pages'], [12])
        self.assertEqual(r['extra_declared_pages'], [99])

    def test_pdf_pages_field_present_detection(self):
        self.assertTrue(pdf_pages_field_present(dict(pdf_pages=[])))
        self.assertTrue(pdf_pages_field_present(dict(pdf_pages=None)))
        self.assertFalse(pdf_pages_field_present(dict(printed_pages=[1])))
        self.assertFalse(pdf_pages_field_present(None))

    def test_no_mutation_of_input_ref(self):
        ref = unique_ref([5])
        import copy
        snapshot = copy.deepcopy(ref)
        classify_pdf_consistency(ref, has_pdf_pages_field=True, pdf_pages_declared=[3, 5])
        self.assertEqual(ref, snapshot)


class ResolveReviewWithPdfConsistencyTests(unittest.TestCase):
    def setUp(self):
        self.base = dict(queue_id='Q', event_id='E', source_sha256='a' * 64, physical_pages=2,
                          page_labels=[dict(physical_page=i, printed_page=None, method='NONE') for i in (1, 2)])
        self.supp = dict(self.base, patches=[
            dict(physical_page=1, scheme='REPORT_NUMERIC_FOOTER', printed_page=5, method='OCR', form_page=None, form_total=None, label_raw='5'),
        ], duplicate_section_observations=[])
        self.review = dict(queue_id='Q', event_id='E',
                            facts=[dict(id='F', source_refs=[dict(section='s', printed_pages=[5], pdf_pages=[3, 1])])],
                            attributes=[])

    def test_matches_plain_resolve_review_resolution(self):
        plain = resolve_review(self.base, self.supp, self.review)
        annotated = resolve_review_with_pdf_consistency(self.base, self.supp, self.review)
        self.assertEqual(plain['refs'][0]['status'], annotated['refs'][0]['status'])
        self.assertEqual(plain['refs'][0]['items'], annotated['refs'][0]['items'])

    def test_pdf_consistency_attached(self):
        annotated = resolve_review_with_pdf_consistency(self.base, self.supp, self.review)
        pc = annotated['refs'][0]['pdf_consistency']
        self.assertEqual(pc['status'], 'MATCH')
        self.assertEqual(pc['extra_declared_pages'], [3])

    def test_no_approval_flags(self):
        annotated = resolve_review_with_pdf_consistency(self.base, self.supp, self.review)
        for k in ('historical_input_verified', 'eligible', 'approved', 'can_ship', 'actual_data_import'):
            self.assertFalse(annotated[k])


if __name__ == '__main__':
    unittest.main()
