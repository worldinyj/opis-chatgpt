# C10-PRE-R5-E2D-R1: MATCH 품질지표 추가 (ChatGPT 독립 검토 반영)

## 배경

Phase 1(E2D, 커밋 `b2b7e9f`)에 대한 ChatGPT 독립 검토 피드백을 반영하여, 기존
`MATCH` 판정 자체는 변경하지 않고 보조 품질지표를 추가했다. `r5_pdf_consistency.py`의
`STATUSES`(6종)와 전체 상태 집계(MATCH 2,025 / NOT_DECLARED 2,179 /
UNVERIFIABLE 431 / MISMATCH 0 / AMBIGUOUS 0)는 **완전히 동일**하게 유지된다
(회귀 테스트 `test_pdf_consistency_corpus_run.py`로 고정).

## 1~2. 신규 보조 지표

`classify_pdf_consistency()` 반환값에 다음 필드를 추가(기존 필드는 그대로 유지):

| 필드 | 설명 | 적용 범위 |
|---|---|---|
| `match_quality` | `EXACT_MATCH`(선언=해석 결과 동일) / `SUPERSET_MATCH`(선언이 더 넓음) | `status == MATCH`일 때만 |
| `extra_page_count` | 추가 선언 페이지 수 | MATCH/AMBIGUOUS/MISMATCH |
| `extra_page_ratio` | 추가 선언 페이지 수 / 전체 선언 페이지 수 | MATCH/AMBIGUOUS/MISMATCH |
| `broad_citation_candidate` | `extra_page_ratio >= 0.5` 또는 `extra_page_count >= 3` | 위와 동일, 전문가 검토 후보 표시용(오류 확정 아님) |

## 3~4. 과도하게 넓은 페이지 인용 후보

**전체 4,635건 중 `broad_citation_candidate = True`는 단 1건.**

```
GEMINI / ROOT-001 / FACT:GEMINI-F01 / ref_index 0
선언: [3, 5], 해석된 물리 페이지: [5], 추가: [3] (비율 0.5)
```

이 참조는 R5-E1이 이미 사람이 직접 분류하며 "추가 페이지가 사건 요약에 해당,
전체 내용 확인 필요"라고 적어둔 바로 그 레코드다(`route: EXTRA_SUMMARY_PAGE_EXPLAINS_NUMERIC_DIFFERENCE`,
`reason: "...verify full content"`). 즉 새 자동 지표가 **기존에 사람이 이미
주의를 기울였던 레코드와 정확히 일치**하는 것을 재확인했을 뿐, 새로운 오류를
주장하지 않는다. 이 지표는 전문가 검토 후보로만 분류되며 자동으로 MISMATCH나
오류로 격상되지 않는다(요구사항 4 준수, 로직에서 강제).

`match_quality` 전체 분포: `EXACT_MATCH` 1,947건, `SUPERSET_MATCH` 78건
(78은 E2C에서 식별한 "NUMERIC_CANDIDATE_CONFLICT에서 해소된" 레코드 수와 정확히
일치 — 전부 추가 요약 페이지 유형임을 재확인).

## 5. CLAUDE NOT_DECLARED/UNVERIFIABLE = 검증 완료 아님

회귀 테스트 `test_claude_not_declared_and_unverifiable_are_not_treated_as_verified`
추가: CLAUDE 2,257건 전부(`NOT_DECLARED` 2,133 + `UNVERIFIABLE` 124) 각각에
대해 `semantic_verified`/`eligible`가 `False`임을 테스트로 강제. 두 상태 모두
"아직 판단할 근거가 부족하다"는 뜻이며 "통과했다"는 뜻이 아님을 산출물·보고서
전체에 명시했다.

## 6. 4,635건 전수 집계 무결성

`test_full_4635_accounting_no_omission`: 6개 상태값 합계가 정확히 4,635이고,
모든 참조가 6종 상태 중 정확히 하나로 분류됨을 테스트로 고정. 누락 0건.

## 7. 네 가지 검증 축의 독립 관리

PROGRESS.json에 아래 네 축을 별도 키 네임스페이스로 유지(상호 간 자동 전이
없음):

| 축 | 담당 | 현재 상태 |
|---|---|---|
| 구조적 검증(인쇄 페이지 해석) | `r5_page_resolver` | ALL_UNIQUE_CANDIDATES 등, E2B/E2C에서 실행 |
| 구조적 검증(pdf_pages 자기일치성) | `r5_pdf_consistency` | MATCH 등 6종, 이번 E2D/E2D-R1 |
| 의미적 근거 검증 | 미구현(전문가 영역) | `semantic_verified: false` 전건 유지 |
| 전문가 최종 승인 | 미구현(전문가 영역) | `approved/eligible/can_ship`: false 전건 유지 |

## 회귀시험

기존 74개 + 신규 9개(품질지표 경계조건 5 + corpus 전수 4: match_quality 분포,
broad_citation 식별, Claude 비검증 확인, 4,635 누락 검증) = **83/83 PASS**.

## 제약사항 준수

기존 MATCH 판정 로직 자체는 변경 없음(하위 호환), R5-D/R5-E1/E2B/E2C/E2D
산출물 무수정, approved/eligible/can_ship/actual_data_import 전부 false
유지, 과도 인용 1건을 오류로 확정하지 않고 전문가 검토 후보로만 표시.
