import unittest

from r5_chatgpt_vote_translation_draft import (
    translate_chatgpt_role, gemini_claude_role_already_native, CHATGPT_ROLE_VOCABULARY,
    DRAFT_CHATGPT_TO_VOTE_LETTER,
)


class TranslateChatgptRoleTests(unittest.TestCase):
    def test_all_six_known_roles_translate(self):
        for role in CHATGPT_ROLE_VOCABULARY:
            letter = translate_chatgpt_role(role)
            self.assertIn(letter, 'DIAHPN')

    def test_direct_and_indirect_map_to_selected_letters(self):
        self.assertEqual(translate_chatgpt_role('DIRECT_REVIEW_CANDIDATE'), 'D')
        self.assertEqual(translate_chatgpt_role('INDIRECT_REVIEW_CANDIDATE'), 'I')

    def test_pending_maps_to_deferred_letter(self):
        self.assertEqual(translate_chatgpt_role('ADDITIONAL_REVIEW_PENDING'), 'A')

    def test_unknown_role_raises(self):
        with self.assertRaises(ValueError):
            translate_chatgpt_role('SOMETHING_NEW')

    def test_mapping_table_covers_exactly_the_known_vocabulary(self):
        self.assertEqual(set(DRAFT_CHATGPT_TO_VOTE_LETTER), set(CHATGPT_ROLE_VOCABULARY))

    def test_h_letter_intentionally_unused_by_draft(self):
        self.assertNotIn('H', DRAFT_CHATGPT_TO_VOTE_LETTER.values())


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
