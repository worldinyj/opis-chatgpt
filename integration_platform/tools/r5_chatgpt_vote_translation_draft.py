"""C10-PRE-R5-E2F / Track C-1: ChatGPT role -> D/I/A/H/P/N mapping review.

Authoritative sources consulted (not assumed):
  - prompts/independent_ai_review_v1.0.md lines 27-32: the common D/I/A/H/P/N
    definitions given to ALL THREE models.
      D: 조사 사실/평가가 구체적 미진 행동과 명시적으로 연결 -> 선정
      I: 직접 명시는 아니나 타당한 논리로 연결되는 미진 후보 -> 선정
      A: 관련성은 있으나 근거 부족, 별도 증거/판단 필요 -> 판단보류
      H: 교육 가설·토론에 유용하나 미진 행동의 근거 부족 -> 미선정
      P: 긍정 행동의 근거; 미진 후보로 채택할 근거 없음 -> 미선정
      N: 현재 근거 부족 또는 관련 낮음; 양호 판정 아님 -> 미선정
  - docs/ATTRIBUTE_ROLE_NORMALIZATION_V1.md (Phase 3-C, ChatGPT-specific):
    "D 직접검토, I 간접검토, H 교육가설, P 긍정학습, 추가검토 대기, 기존
    미선정(근거부족·낮은 관련성의 잔여집합)이다. **마지막 두 역할은 개별
    근거 재판정이 아니다.**"
  - standards/attribute_roles_v1.schema.json: the six-category role enum,
    and review_scope (CORE_AUTHOR_REVIEW vs LEGACY_ONLY_NOT_INDIVIDUALLY_REVIEWED).

Finding (confirmed against the real corpus, not inferred): across all
1,520 ChatGPT entries, 'role' and 'review_scope' correlate perfectly --
DIRECT_REVIEW_CANDIDATE/INDIRECT_REVIEW_CANDIDATE/EDUCATION_ONLY/
POSITIVE_LEARNING are 100% CORE_AUTHOR_REVIEW (297 entries, 19.5%); the
other two categories (ADDITIONAL_REVIEW_PENDING 717 +
INSUFFICIENT_OR_LOW_RELEVANCE_LEGACY 506 = 1,223 entries, 80.5%) are 100%
LEGACY_ONLY_NOT_INDIVIDUALLY_REVIEWED. ATTRIBUTE_ROLE_NORMALIZATION_V1.md
explicitly documents that these last two are NOT individual evidence
re-adjudications -- they are a residual bucket from an earlier process,
not an independent per-attribute judgment ChatGPT made under the current
review. Treating them as a genuine D/I/A/H/P/N vote would misrepresent
"never individually assessed" as "assessed and found insufficient" --
exactly the kind of judgment this session must not make unilaterally
(user constraint 10: no policy is adopted here).

This module therefore proposes a CONDITIONAL, two-tier mapping rather
than a forced one-to-one table, per user instruction 4:
  - RECOMMENDED (documented, high confidence): the four CORE_AUTHOR_REVIEW
    categories map 1:1 to D/I/H/P, citing the Phase-3C doc's own letter
    labels verbatim.
  - UNDETERMINED (two LEGACY_ONLY categories): no letter is assigned by
    default; translate_chatgpt_role() returns None and
    individually_reviewed=False, because the documentation says these
    were never individually re-judged.
  - ALTERNATIVE_NAIVE (for sensitivity analysis ONLY, in
    r5_chatgpt_mapping_simulation.py, NOT recommended): forces the two
    legacy categories into A and N respectively, to show how much the
    3-model consensus result would change if that unsupported
    assumption were made.

Nothing here is wired into c04_consensus.py, c02_sqlite.py, or any
import/approval path. No policy is adopted; this is material for expert
review (user constraint 10).
"""

ROLE = dict(D='선정', I='선정', A='판단보류', H='미선정', P='미선정', N='미선정')

CHATGPT_ROLE_VOCABULARY = (
    'DIRECT_REVIEW_CANDIDATE', 'INDIRECT_REVIEW_CANDIDATE', 'EDUCATION_ONLY',
    'POSITIVE_LEARNING', 'ADDITIONAL_REVIEW_PENDING', 'INSUFFICIENT_OR_LOW_RELEVANCE_LEGACY',
)

CORE_AUTHOR_REVIEW_CATEGORIES = (
    'DIRECT_REVIEW_CANDIDATE', 'INDIRECT_REVIEW_CANDIDATE', 'EDUCATION_ONLY', 'POSITIVE_LEARNING',
)
LEGACY_RESIDUAL_CATEGORIES = ('ADDITIONAL_REVIEW_PENDING', 'INSUFFICIENT_OR_LOW_RELEVANCE_LEGACY')

# RECOMMENDED mapping: only the four individually-reviewed categories,
# taken verbatim from docs/ATTRIBUTE_ROLE_NORMALIZATION_V1.md's own
# "D 직접검토, I 간접검토, H 교육가설, P 긍정학습" labels.
RECOMMENDED_CORE_MAPPING = {
    'DIRECT_REVIEW_CANDIDATE': 'D',
    'INDIRECT_REVIEW_CANDIDATE': 'I',
    'EDUCATION_ONLY': 'H',
    'POSITIVE_LEARNING': 'P',
}

# ALTERNATIVE_NAIVE: forces the two legacy-residual categories into a
# letter, as if they were genuine individual judgments. Kept only for
# the sensitivity analysis in r5_chatgpt_mapping_simulation.py; this
# session does not recommend ever using it for an actual vote.
ALTERNATIVE_NAIVE_LEGACY_MAPPING = {
    'ADDITIONAL_REVIEW_PENDING': 'A',
    'INSUFFICIENT_OR_LOW_RELEVANCE_LEGACY': 'N',
}

# Deprecated name kept only so existing imports in E2E's compatibility
# check (which predates this correction) still resolve; its values are
# RECOMMENDED_CORE_MAPPING's four confirmed entries plus the naive
# legacy guesses, i.e. identical to what E2E actually ran. E2E's own
# conclusion ("fully translatable") is reproduced unchanged by this
# table; the correction here is about recommending against actually
# using the legacy half of it, not about the E2E numbers being wrong.
DRAFT_CHATGPT_TO_VOTE_LETTER = dict(RECOMMENDED_CORE_MAPPING, **ALTERNATIVE_NAIVE_LEGACY_MAPPING)


def translate_chatgpt_role(chatgpt_role):
    """Returns (letter_or_None, individually_reviewed: bool, basis: str).
    Raises on any role outside the six known values. For the two legacy
    categories, letter is None and individually_reviewed is False --
    callers must not substitute a guessed letter without the caller's
    own explicit sensitivity-analysis opt-in."""
    if chatgpt_role not in CHATGPT_ROLE_VOCABULARY:
        raise ValueError('unknown ChatGPT role: ' + repr(chatgpt_role))
    if chatgpt_role in RECOMMENDED_CORE_MAPPING:
        return RECOMMENDED_CORE_MAPPING[chatgpt_role], True, 'ATTRIBUTE_ROLE_NORMALIZATION_V1.md core-author letter'
    return None, False, 'ATTRIBUTE_ROLE_NORMALIZATION_V1.md: legacy residual, not an individual re-adjudication'


def gemini_claude_role_already_native(role, review_result):
    """Verifies (does not assume) that a GEMINI/CLAUDE role value is
    already one of the native D/I/A/H/P/N letters whose implied
    review_result (via ROLE) matches the declared review_result exactly.
    Returns True/False; raises only on a role outside the six-letter
    vocabulary entirely."""
    if role not in ROLE:
        raise ValueError('unknown vote letter: ' + repr(role))
    return ROLE[role] == review_result
