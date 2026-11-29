import json
import unittest

from event_registry import events
from independent_input_package import build, FORBIDDEN_KEYS, _assert_no_forbidden_content


def _flatten_keys(obj, out):
    if isinstance(obj, dict):
        for k, v in obj.items():
            out.add(k)
            _flatten_keys(v, out)
    elif isinstance(obj, list):
        for v in obj:
            _flatten_keys(v, out)


class IndependentInputPackageTests(unittest.TestCase):
    def test_source_metadata_actually_has_an_analysis_block_to_exclude(self):
        """Sanity check that the exclusion is doing real work, not
        vacuously passing because there was nothing to exclude."""
        e = events()[0]
        self.assertIn('analysis', e['metadata'])

    def test_package_for_every_event_has_no_forbidden_key(self):
        for e in events():
            pkg = build(e['queue_id'])  # raises AssertionError internally if violated
            keys = set()
            _flatten_keys(pkg, keys)
            self.assertFalse(keys & FORBIDDEN_KEYS, e['queue_id'])

    def test_package_contains_40_attributes_across_10_principles(self):
        pkg = build('ROOT-001')
        principles = pkg['standard']['principles']
        self.assertEqual(len(principles), 10)
        self.assertEqual(sum(len(p['attributes']) for p in principles), 40)

    def test_package_carries_pdf_identity_for_self_verification(self):
        pkg = build('ROOT-001')
        self.assertIsNotNone(pkg['original_pdf_identity']['sha256'])
        self.assertIsNotNone(pkg['original_pdf_identity']['page_count'])

    def test_package_is_json_serializable(self):
        pkg = build('ROOT-001')
        json.dumps(pkg, ensure_ascii=False)  # raises on anything non-serializable

    def test_assert_helper_actually_detects_a_violation(self):
        with self.assertRaises(AssertionError):
            _assert_no_forbidden_content(dict(nested=dict(role='D')))


if __name__ == '__main__':
    unittest.main()
