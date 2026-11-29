# C10-PRE-R5-E2D: pdf_pages 자기일치성 이중 검증체계 구축 보고서

## 배경

E2C에서 확인된 공백 — 현재 `r5_page_resolver`/`r5_reference_adapter`는 인쇄
페이지 번호의 중립 census 해석만 검사하고, 모델 자체 선언 `pdf_pages`와의
일치 여부는 검사하지 않음 — 을 해소하기 위해 **독립된 두 번째 검증 축**을
신설했다. 사용자 지시에 따라 GEMINI 227건은 구조적 예외 집계로 채택하고,
감소한 124건은 완전한 검증 완료로 간주하지 않으며, 모든 의미적 근거 검증
대상은 그대로 유지한 채 진행했다.

## 1~2. 기존 검증 범위 분석과 두 항목의 분리

- `r5_page_resolver.resolve_reference`: 인쇄 페이지 → 중립 census 물리
  페이지 해석(ALL_UNIQUE_CANDIDATES / MANUAL_REVIEW_REQUIRED /
  NO_PRINTED_PAGE_DECLARED). **변경하지 않음.**
- 신규 `integration_platform/tools/r5_pdf_consistency.py`:
  `classify_pdf_consistency()`는 이미 산출된 `ref['status']`/`ref['items']`를
  **읽기만** 하고, 모델이 선언한 `pdf_pages`와 비교한다. 두 축이 하나의
  상태로 합쳐지지 않도록 `resolve_review_with_pdf_consistency()`가 각 참조에
  `pdf_consistency`를 별도 하위 필드로 부착하며, 기존 `status`/`items`는
  `r5_page_resolver.resolve_review`와 **완전히 동일**함을 회귀 테스트로
  고정했다(`test_matches_plain_resolve_review_resolution`).

## 3~5. pdf_pages 판정 기준과 6가지 상태

검토 결과(전체 4,635건 실측): 페이지 번호는 전부 정수, `pdf_pages` 키는
단 하나도 결측 없음(전수 존재), 범위(`"10-12"`) 표기 없음 — 즉 현재 코퍼스에는
자료 버전 혼재나 비정형 표기가 없음을 먼저 실측으로 확인했다(가정이 아님).

판정 로직(`classify_pdf_consistency`):

| 상태 | 조건 | 비고 |
|---|---|---|
| NOT_APPLICABLE | 스키마에 `pdf_pages` 키 자체가 없음 | 현재 114건 코퍼스에서 0건 관찰(향후 스키마 대비 유지) |
| UNVERIFIABLE | 인쇄 페이지 해석이 `ALL_UNIQUE_CANDIDATES`가 아님 | 비교 기준이 될 "정답" 물리 페이지가 없어 판정 보류 |
| NOT_DECLARED | `pdf_pages`가 빈 배열/null | 해석은 유일하지만 모델이 선언하지 않음 |
| MATCH | 해석된 물리 페이지 ⊆ 선언된 pdf_pages | **요약 페이지 등 추가 선언은 오류로 보지 않음**(4항 요건) |
| AMBIGUOUS | 부분 교집합(일부만 일치) | 자동으로 오류 확정하지 않고 전문가 검토로 분류 |
| MISMATCH | 교집합 0 | 완전 불일치 |

경계조건 12건 + 통합 테스트 3건으로 각 상태 전환 조건을 고정했다
(`test_r5_pdf_consistency.py`, 15개 전부 통과).

## 6. 모델별 스키마 반영

세 모델 전부 `pdf_pages` 키를 보유함을 실측으로 확인(강제 아님, 측정값):
ChatGPT(`ATTRIBUTE_ROLES.entries[].evidence.source_refs[]`), Gemini/Claude
(`facts/attributes[].source_refs[]`) 모두 `pdf_pages` 필드 존재. 단, **Claude는
2,133건 전부 빈 배열**(`NOT_DECLARED`)이고 ChatGPT는 **445건 전부 비어있지 않음**
(`NOT_DECLARED` 0건) — 모델별 실제 사용 패턴이 다르므로 동일한 결과를 강제하지
않고 측정된 그대로 기록했다.

## 7. 전체 114건 / 4,635건 전수 실행

명령: `python3 integration_platform/tools/r5_pdf_consistency_corpus_run.py . integration_platform/acceptance/c10_pre_r5/RAW_JSON_REPLAY_MANIFEST_V1.json`

결과(`PDF_PAGES_SELF_CONSISTENCY_CORPUS_RUN_V1.json`, 전체 4,635건 보존):

| 모델 | MATCH | NOT_DECLARED | UNVERIFIABLE | MISMATCH | AMBIGUOUS |
|---|---|---|---|---|---|
| CHATGPT | 445 | 0 | 80 | 0 | 0 |
| GEMINI | 1,580 | 46 | 227 | 0 | 0 |
| CLAUDE | 0 | 2,133 | 124 | 0 | 0 |
| **합계** | **2,025** | **2,179** | **431** | **0** | **0** |

**핵심 발견**: 4,635건 전체에서 **MISMATCH·AMBIGUOUS가 단 한 건도 없다.**
모델이 스스로 선언한 `pdf_pages`가 중립 census 해석과 실제로 충돌하는
사례는 발견되지 않았다. 다만 이는 **구조적 자기일치성**에 대한 결론이며,
인용이 실제로 해당 사실을 뒷받침하는지(의미적 정확성)와는 무관하다.

## 8~9. GEMINI 124건/227건 참조 단위 교차검증

도구: `integration_platform/tools/r5_e2d_gemini_crosscheck.py` (신규
테스트 3개). E2C에서 확정한 GEMINI 옛 예외 351건(전수) 각각에 신규
`pdf_consistency` 상태를 결합했다.

| pdf_consistency_status | 건수 | E2C 대응 |
|---|---|---|
| MATCH | 78 | 옛 124건 중 `NUMERIC_CANDIDATE_CONFLICT` 78건 |
| NOT_DECLARED | 46 | 옛 124건 중 `PHYSICAL_PAGE_NOT_DECLARED` 46건 |
| UNVERIFIABLE | 227 | 옛 227건(현재도 구조적 예외) |
| **합계** | **351** | 351건과 정확히 일치 |

`no_double_counting = True`, `no_unclassified_reference = True` — 교집합·
합집합 검증 결과 **중복 집계와 누락이 전혀 없음**을 테스트로 확정
(`test_partition_is_clean`). 즉 124건은 전부 MATCH(78) 또는 NOT_DECLARED(46)로
깨끗하게 떨어지고, 227건은 전부 UNVERIFIABLE로 떨어지며, 어느 쪽도 겹치지
않는다.

**결론**: E2C에서 우려했던 "124건이 자기일치성 신호를 숨기고 있을 수 있다"는
가능성은 실제 실행으로 배제되었다 — 124건 중 MISMATCH나 AMBIGUOUS는 0건이다.
그러나 이것이 "검증 완료"를 의미하지 않는다: MATCH/NOT_DECLARED 전건은 여전히
`semantic_verified: false`, `eligible: false`로 유지된다(사용자 지시 준수).

## 10. 회귀시험 및 경계조건 테스트

명령: `cd integration_platform/tools && python3 -m pytest test_r5_raw_replay.py test_r5_raw_replay_exception_audit.py test_r5_reference_adapter.py test_r5_page_resolver.py test_r5_gemini_exception_delta_audit.py test_r5_gemini_review_package_v2.py test_r5_pdf_consistency.py test_r5_pdf_consistency_corpus_run.py test_r5_e2d_gemini_crosscheck.py -v`

**74/74 PASS** (기존 51 + 신규 23: 경계조건 12 + 통합 3 + 전수실행 5 + 교차검증 3).
전체 로그: `integration_platform/acceptance/c10_pre_r5/C10_PRE_R5_E2D_EXECUTION_LOG.txt`.

## 11. 전문가 검토용 산출물

- `integration_platform/acceptance/c10_pre_r5/PDF_PAGES_SELF_CONSISTENCY_CORPUS_RUN_V1.json` (전체 4,635건)
- `integration_platform/acceptance/c10_pre_r5/GEMINI_PDF_CONSISTENCY_CROSSCHECK_V1.json` (351건 교차검증)
- CSV: `GEMINI_351_PDF_CONSISTENCY_PARTITION.csv`
- Markdown: `GEMINI_351_PDF_CONSISTENCY_PARTITION.md`

## 전문가 검토 필요 목록

1. MATCH로 분류된 78건("추가 요약 페이지" 포함 추정)과 NOT_DECLARED 46건이
   의미적으로도 타당한지 — 구조적 MATCH/NOT_DECLARED는 최종 승인 근거가 될
   수 없음.
2. `NOT_APPLICABLE`은 현재 데이터에서 0건이나, 향후 신규 모델/스키마 추가 시
   재검토 필요.
3. AMBIGUOUS/MISMATCH가 0건으로 나온 것이 "현재 코퍼스의 특성"인지, 검사
   로직이 지나치게 관대한지에 대한 전문가 재확인(특히 "추가 선언 페이지는
   항상 허용"이라는 MATCH 정의의 타당성).

## 제약사항 준수

원본 분석 원본 무수정(읽기 전용), R5-D/R5-E1/E2B/E2C 산출물 무수정(신규
파일로만 추가), Track A/B 미접촉, main 미접촉, DB 미반영,
approved/eligible/can_ship/actual_data_import 전부 false, 미실행 테스트의
성공 기록 없음(74건 전부 이 세션에서 실행 확인).
