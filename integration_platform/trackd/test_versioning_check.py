import unittest

from versioning_check import classify


class VersioningCheckTests(unittest.TestCase):
    def test_valid_new_path_accepted(self):
        result = classify('chatgpt/cases/2025/250112W2/v1/review.json', queue_id='ROOT-001')
        self.assertTrue(result['ok'], result)
        self.assertEqual(result['version'], 1)

    def test_legacy_cases_path_rejected(self):
        result = classify('cases/2025/250112W2/review_package/ATTRIBUTE_ROLES_V1.json')
        self.assertFalse(result['ok'])
        self.assertEqual(result['reason'], 'LEGACY_PATH_NEVER_A_VALID_TARGET')

    def test_wrong_shape_rejected(self):
        self.assertFalse(classify('chatgpt/250112W2.json')['ok'])
        self.assertFalse(classify('chatgpt/cases/250112W2/v1/review.json')['ok'])  # missing year dir

    def test_event_id_mismatch_rejected(self):
        result = classify('chatgpt/cases/2025/WRONG_EVENT/v1/review.json', queue_id='ROOT-001')
        self.assertFalse(result['ok'])
        self.assertEqual(result['reason'][:19], 'EVENT_ID_MISMATCH: ')

    def test_gemini_own_path_shape_is_not_a_valid_chatgpt_target(self):
        result = classify('gemini/cases/2025/250112W2/v1/review.json')
        self.assertFalse(result['ok'])
        self.assertEqual(result['reason'], 'DOES_NOT_MATCH_chatgpt/cases/<year>/<event_id>/v<N>/<file>')

    def test_no_existing_versions_yet_for_any_real_event(self):
        """Nothing has been written to chatgpt/cases/ yet in this
        repository state -- the version list must be truthfully empty,
        not fabricated."""
        result = classify('chatgpt/cases/2025/250112W2/v1/review.json', queue_id='ROOT-001')
        self.assertEqual(result['existing_versions'], [])

    def test_version_zero_rejected(self):
        self.assertFalse(classify('chatgpt/cases/2025/250112W2/v0/review.json')['ok'])


if __name__ == '__main__':
    unittest.main()
