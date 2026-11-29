import unittest

from r5_chatgpt_vote_translation_draft import (
    translate_chatgpt_role, gemini_claude_role_already_native, CHATGPT_ROLE_VOCABULARY,
    CORE_AUTHOR_REVIEW_CATEGORIES, LEGACY_RESIDUAL_CATEGORIES, RECOMMENDED_CORE_MAPPING,
    ALTERNATIVE_NAIVE_LEGACY_MAPPING,
)


class TranslateChatgptRoleTests(unittest.TestCase):
    def test_core_author_review_categories_translate_with_a_letter(self):
        for role in CORE_AUTHOR_REVIEW_CATEGORIES:
            letter, individually_reviewed, basis = translate_chatgpt_role(role)
            self.assertIn(letter, 'DIHP')
            self.assertTrue(individually_reviewed)
            self.assertIn('core-author', basis)

    def test_legacy_residual_categories_return_no_letter(self):
        for role in LEGACY_RESIDUAL_CATEGORIES:
            letter, individually_reviewed, basis = translate_chatgpt_role(role)
            self.assertIsNone(letter)
            self.assertFalse(individually_reviewed)
            self.assertIn('legacy residual', basis)

    def test_direct_and_indirect_map_to_selected_letters(self):
        self.assertEqual(translate_chatgpt_role('DIRECT_REVIEW_CANDIDATE')[0], 'D')
        self.assertEqual(translate_chatgpt_role('INDIRECT_REVIEW_CANDIDATE')[0], 'I')

    def test_education_only_maps_to_h_per_normalization_doc(self):
        """docs/ATTRIBUTE_ROLE_NORMALIZATION_V1.md: 'H 교육가설' -- not P."""
        self.assertEqual(translate_chatgpt_role('EDUCATION_ONLY')[0], 'H')

    def test_positive_learning_maps_to_p(self):
        self.assertEqual(translate_chatgpt_role('POSITIVE_LEARNING')[0], 'P')

    def test_unknown_role_raises(self):
        with self.assertRaises(ValueError):
            translate_chatgpt_role('SOMETHING_NEW')

    def test_vocabulary_is_exactly_core_plus_legacy(self):
        self.assertEqual(set(CHATGPT_ROLE_VOCABULARY),
                          set(CORE_AUTHOR_REVIEW_CATEGORIES) | set(LEGACY_RESIDUAL_CATEGORIES))

    def test_recommended_mapping_covers_only_core_categories(self):
        self.assertEqual(set(RECOMMENDED_CORE_MAPPING), set(CORE_AUTHOR_REVIEW_CATEGORIES))

    def test_alternative_naive_mapping_covers_only_legacy_categories(self):
        self.assertEqual(set(ALTERNATIVE_NAIVE_LEGACY_MAPPING), set(LEGACY_RESIDUAL_CATEGORIES))

    def test_h_letter_used_only_by_education_only(self):
        self.assertEqual([k for k, v in RECOMMENDED_CORE_MAPPING.items() if v == 'H'], ['EDUCATION_ONLY'])


class GeminiClaudeNativeCheckTests(unittest.TestCase):
    def test_matching_role_and_result_is_native(self):
        self.assertTrue(gemini_claude_role_already_native('D', '선정'))
        self.assertTrue(gemini_claude_role_already_native('N', '미선정'))
        self.assertTrue(gemini_claude_role_already_native('A', '판단보류'))

    def test_mismatched_result_is_not_native(self):
        self.assertFalse(gemini_claude_role_already_native('D', '미선정'))

    def test_unknown_letter_raises(self):
        with self.assertRaises(ValueError):
            gemini_claude_role_already_native('X', '선정')


if __name__ == '__main__':
    unittest.main()
