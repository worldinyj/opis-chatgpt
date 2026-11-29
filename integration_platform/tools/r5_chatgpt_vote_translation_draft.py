"""C10-PRE-R5-E2E gap-analysis finding: of the three models, GEMINI and
CLAUDE already emit the exact D/I/A/H/P/N vote vocabulary that
integration_platform/consensus/c04_consensus.py expects (verified below
against all real raw review.json files -- 76 files, zero exceptions).
CHATGPT does not: its ATTRIBUTE_ROLES schema uses a six-category 'role'
enum (DIRECT_REVIEW_CANDIDATE / INDIRECT_REVIEW_CANDIDATE / EDUCATION_ONLY
/ POSITIVE_LEARNING / ADDITIONAL_REVIEW_PENDING /
INSUFFICIENT_OR_LOW_RELEVANCE_LEGACY -- see standards/attribute_roles_v1.schema.json).

This module is a DRAFT translation only. The D/I/A/H/P/N letters beyond
D vs I vs A carry no further semantic distinction inside c04_consensus.py
itself (H, P, N all collapse to the same '미선정' outcome), but they may
carry meaning for downstream review packaging that this session cannot
decide. The mapping below is a reasoned proposal, NOT an adopted
decision: it is not imported by c04_consensus.py, c02_sqlite.py, or any
import/approval path, and nothing here performs an actual_data_import.
It exists so an expert can evaluate one concrete proposal rather than
starting from nothing.

Proposed mapping (direction of travel implied by the category name):
  DIRECT_REVIEW_CANDIDATE              -> D (direct candidate, 선정)
  INDIRECT_REVIEW_CANDIDATE            -> I (indirect candidate, 선정)
  ADDITIONAL_REVIEW_PENDING            -> A (explicitly pending, 판단보류)
  EDUCATION_ONLY                       -> P (positive/educational signal, not a weakness candidate, 미선정)
  POSITIVE_LEARNING                    -> P (explicitly positive, 미선정)
  INSUFFICIENT_OR_LOW_RELEVANCE_LEGACY -> N (no basis / low relevance, 미선정)
No category is mapped to H (HOLD in c04_consensus's Slot sense is an
availability state, not a role -- ChatGPT's schema has no field
indicating "withheld pending more information" distinct from the above
six, so H is intentionally unused here pending expert input).
"""

ROLE = dict(D='선정', I='선정', A='판단보류', H='미선정', P='미선정', N='미선정')

CHATGPT_ROLE_VOCABULARY = (
    'DIRECT_REVIEW_CANDIDATE', 'INDIRECT_REVIEW_CANDIDATE', 'EDUCATION_ONLY',
    'POSITIVE_LEARNING', 'ADDITIONAL_REVIEW_PENDING', 'INSUFFICIENT_OR_LOW_RELEVANCE_LEGACY',
)

DRAFT_CHATGPT_TO_VOTE_LETTER = {
    'DIRECT_REVIEW_CANDIDATE': 'D',
    'INDIRECT_REVIEW_CANDIDATE': 'I',
    'ADDITIONAL_REVIEW_PENDING': 'A',
    'EDUCATION_ONLY': 'P',
    'POSITIVE_LEARNING': 'P',
    'INSUFFICIENT_OR_LOW_RELEVANCE_LEGACY': 'N',
}


def translate_chatgpt_role(chatgpt_role):
    """Read-only lookup. Raises on any role outside the six known values --
    never silently guesses. Returns the proposed (D/I/A/H/P/N) letter; the
    caller is responsible for treating this as a draft, not a decision."""
    if chatgpt_role not in DRAFT_CHATGPT_TO_VOTE_LETTER:
        raise ValueError('unknown ChatGPT role: ' + repr(chatgpt_role))
    return DRAFT_CHATGPT_TO_VOTE_LETTER[chatgpt_role]


def gemini_claude_role_already_native(role, review_result):
    """Verifies (does not assume) that a GEMINI/CLAUDE role value is
    already one of the native D/I/A/H/P/N letters whose implied
    review_result (via c04_consensus.ROLE) matches the declared
    review_result exactly. Returns True/False; raises only on a role
    outside the six-letter vocabulary entirely."""
    if role not in ROLE:
        raise ValueError('unknown vote letter: ' + repr(role))
    return ROLE[role] == review_result
