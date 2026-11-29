# Track C-1: ChatGPT 판정 체계 표준화 검토 보고서 (C10-PRE-R5-E2F)

## 1. 원본 지침 확인

**공통 D/I/A/H/P/N 정의** — `prompts/independent_ai_review_v1.0.md` 27~32행,
ChatGPT·Gemini·Claude 3개 모델에 공통으로 부여된 지침:

| letter | 정의 | 결과 |
|---|---|---|
| D | 조사 사실/평가가 정의의 구체적 미진 행동 또는 관리활동과 명시적으로 연결 | 선정 |
| I | 직접 명시는 아니나 구체적 사건 사실과 타당한 논리로 정의와 연결되는 미진 후보 | 선정 |
| A | 관련성은 있으나 근거 부족, 별도 독립 증거 또는 의미 판단 필요 | 판단보류 |
| H | 교육 가설·토론에는 유용하나 미진 행동의 근거 부족 | 미선정 |
| P | 긍정 행동의 근거; 미진 후보로 채택할 근거 없음 | 미선정 |
| N | 현재 원본에서 근거 부족 또는 관련 낮음; 양호 판정 아님 | 미선정 |

**ChatGPT 전용 6분류 체계** — `standards/attribute_roles_v1.schema.json` +
`docs/ATTRIBUTE_ROLE_NORMALIZATION_V1.md`(Phase 3-C, 원본 지침):

> "40개 표준 속성마다 단 하나의 통계 역할을 할당한다. **D 직접검토, I 간접검토,
> H 교육가설, P 긍정학습**, 추가검토 대기, 기존 미선정(근거부족·낮은 관련성의
> 잔여집합)이다. **마지막 두 역할은 개별 근거 재판정이 아니다.**"

이 한 문장이 핵심이다: ChatGPT의 6분류 중 **4개는 D/I/H/P 문자를 이미 명시적으로
사용하는 재정규화**이고, 나머지 2개(`ADDITIONAL_REVIEW_PENDING`,
`INSUFFICIENT_OR_LOW_RELEVANCE_LEGACY`)는 원본 지침이 스스로 "개별 재판정이
아니다"라고 선언한 **잔여 버킷**이다.

## 2~3. 기존 초안(E2E) 재검토 — 의미적 동등성과 차이

E2E(`r5_chatgpt_vote_translation_draft.py` 최초본)는 `EDUCATION_ONLY`→P,
`POSITIVE_LEARNING`→P로 추측했다. 위 원본 문서 대조 결과 **이는 부정확했다**:
`H 교육가설`이 `EDUCATION_ONLY`에 대응하므로 정답은 `EDUCATION_ONLY`→**H**다.
정정된 매핑:

| ChatGPT role | 제안 letter | 근거 | 확신도 |
|---|---|---|---|
| DIRECT_REVIEW_CANDIDATE | D | "D 직접검토" 명시 | 높음 |
| INDIRECT_REVIEW_CANDIDATE | I | "I 간접검토" 명시 | 높음 |
| EDUCATION_ONLY | **H**(기존 초안의 P 오류 정정) | "H 교육가설" 명시 | 높음 |
| POSITIVE_LEARNING | P | "P 긍정학습" 명시 | 높음 |
| ADDITIONAL_REVIEW_PENDING | **미확정(UNDETERMINED)** | 원본 문서가 "개별 재판정 아님"이라 명시 | 매핑 자체가 부적절 |
| INSUFFICIENT_OR_LOW_RELEVANCE_LEGACY | **미확정(UNDETERMINED)** | 동일 | 매핑 자체가 부적절 |

### 실측 교차검증: review_scope/legacy 플래그와의 완전한 상관관계

전체 1,520건 전수 확인 결과, `role`과 `review_scope`가 **100% 상관**한다
(예외 0건):

| role | review_scope | 건수 |
|---|---|---|
| DIRECT_REVIEW_CANDIDATE | CORE_AUTHOR_REVIEW | 173 |
| INDIRECT_REVIEW_CANDIDATE | CORE_AUTHOR_REVIEW | 80 |
| EDUCATION_ONLY | CORE_AUTHOR_REVIEW | 40 |
| POSITIVE_LEARNING | CORE_AUTHOR_REVIEW | 4 |
| ADDITIONAL_REVIEW_PENDING | LEGACY_ONLY_NOT_INDIVIDUALLY_REVIEWED | 717 |
| INSUFFICIENT_OR_LOW_RELEVANCE_LEGACY | LEGACY_ONLY_NOT_INDIVIDUALLY_REVIEWED | 506 |

즉 **1,520건 중 297건(19.5%)만 ChatGPT가 실제로 개별 검토**했고, **1,223건
(80.5%)은 과거 프로세스에서 넘어온 미검토 잔여 항목**이다. 이는 Gemini·Claude가
전체 속성을 예외 없이 개별 판정(D/I/A/H/P/N 중 하나)한 것과 **근본적으로 다른
성격**이다.

## 4. 일대일 매핑 불가 영역의 처리

요구사항에 따라 `ADDITIONAL_REVIEW_PENDING`/`INSUFFICIENT_OR_LOW_RELEVANCE_LEGACY`를
A/N으로 강제하지 않고 **조건부/미확정 상태**로 유지했다
(`translate_chatgpt_role()`이 `(None, individually_reviewed=False, basis)`를
반환). 이 상태는 기존 `c04_consensus.py`의 `Slot.availability` 중
`MISSING`/`INCOMPLETE`(아직 응답하지 않음)와 구조적으로 가장 가깝다 —
"아직 보지 않음"을 "보고 판단함"으로 둔갑시키지 않기 위함이다.

## 5. 전체 1,520건 매핑 시뮬레이션

도구: `integration_platform/tools/r5_chatgpt_mapping_simulation.py`
(신규 테스트 10개). 결과(`CHATGPT_MAPPING_SIMULATION_V1.json`, 1,520행 전체):

- 개별 검토(297건): D/I/H/P letter 부여
- 잔여(1,223건): RECOMMENDED에서는 미확정(투표 아님), ALTERNATIVE_NAIVE에서는
  각각 A/N으로 강제 변환(민감도 분석 전용, **권고 아님**)

## 6. 민감도 분석 — 매핑 선택이 실제로 얼마나 영향을 주는가

Gemini·Claude의 실제 투표와 결합하여 기존 Rule 1.0(`INTEGRATION_CONTRACT_V1.json`
동일 규칙, `c04_consensus.evaluate()`는 synthetic 키 전용이라 직접 호출하지
않고 동일 규칙만 인용·적용)으로 1,520개 키 전체의 교차판정 상태를 계산했다.

| 상태 | RECOMMENDED(권고) | ALTERNATIVE_NAIVE(강제매핑) |
|---|---|---|
| INTERNAL_CONSENSUS_SELECTED | 191 | 191 |
| PENDING_INPUT | **1,223** | 0 |
| EXPERT_REVIEW_REQUIRED | 106 | **1,329** |

**변화한 키: 1,223개(전체의 80.5%), 전부 동일 방향**(`PENDING_INPUT` →
`EXPERT_REVIEW_REQUIRED`). 강제 매핑을 채택하면 "ChatGPT가 아직 보지 않은"
1,223개 속성이 "3개 AI가 불일치하여 전문가 검토가 필요한" 항목으로 **잘못
보고**된다. `INTERNAL_CONSENSUS_SELECTED`(191건)는 두 시나리오에서 동일 —
이는 ChatGPT가 이미 명시적으로 선정(D/I)한 경우만 해당하므로 매핑 선택에
영향받지 않는다.

**결론: 매핑 정책 선택은 전문가 검토 대상의 규모를 최대 12.5배(106→1,329)
왜곡시킬 수 있다.** 이것이 바로 이 결정을 임의로 확정하지 않아야 하는 이유다.

## 7. HOLD/근거부족/미선정/판단보류 혼동 방지 검증

시뮬레이션 전 구간에서 letter와 결과의 대응이 혼동 없이 유지됨을 확인
(`no_letter_result_conflation: true`): `A↔판단보류`, `D,I↔선정`,
`H,P,N↔미선정` 6개 쌍이 전부 원본 정의와 정확히 일치하며, 어떤 letter도 다른
letter의 결과로 뒤섞이지 않았다. H/P/N이 전부 "미선정"으로 수렴하는 것은
기존 `c04_consensus.py` 자체의 기존 검증된 규칙이며(Phase 3에서 이미 수용),
이번 시뮬레이션이 추가로 혼동을 만든 것은 아니다.

## 8. 추적성

모든 시뮬레이션 행에 `queue_id`, `event_id`, `code`, `chatgpt_raw_role`,
원본 `source_commit`을 보존했다(ChatGPT 원본 → 변환 letter → 교차판정 결과까지
역추적 가능).

## 9. 전문가 검토자료

- CSV(1,520행 전체): `integration_platform/acceptance/c10_pre_r5/CHATGPT_MAPPING_SIMULATION_1520.csv`
- JSON(원본 데이터): `integration_platform/acceptance/c10_pre_r5/CHATGPT_MAPPING_SIMULATION_V1.json`
- 본 Markdown 보고서

## 10. 미확정 선언

이 보고서와 코드 어디에도 매핑 정책을 "확정"하거나 `c04_consensus.py`,
`c02_sqlite.py`, 임포트/승인 경로에 연결한 곳이 없다. `PROGRESS.json`에
`requires_expert_review`로 별도 분류했다.

## 테스트

신규 20개(`test_r5_chatgpt_vote_translation_draft.py` 10 재작성 +
`test_r5_vote_vocabulary_compatibility_check.py` 2 추가 +
`test_r5_chatgpt_mapping_simulation.py` 10). 기존 E2E의
`r5_vote_vocabulary_compatibility_check.py`는 수정된 `translate_chatgpt_role()`
반환형(3-튜플)에 맞춰 업데이트했으며, E2E가 산출한 "ChatGPT 전건 매핑 가능"
결론 자체는 유지되나 "개별 검토 297건 vs 잔여 1,223건" 구분이 추가되었다.

## 제약사항 준수

독립 분석 원본 무수정, Track A/B 미접촉, main 미접촉, 운영 DB 미반영, 매핑
정책 임의 확정 금지, approved/eligible/can_ship/actual_data_import 전부
false 유지.
