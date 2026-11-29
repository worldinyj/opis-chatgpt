# C10-PRE-R5-E2C: GEMINI 구조적 예외 351→227 참조 단위 전수 재검증 보고서

## 배경

E2B에서 ChatGPT(80)·Claude(124)는 정확히 재현되었으나 GEMINI는 351건(R5-D)
대비 실제 실행 227건으로 불일치했다. 이번 E2C는 사용자 지시에 따라 **잠정적
기술 기준**(227)을 채택하되, 그 근거를 참조(reference) 단위로 전수 추적하여
근본 원인을 확정하고, 기존 R5-D/R5-E1 산출물을 그대로 보존한 채 신규 산출물로
만 결과를 기록한다. 이 변경은 의미적 근거 검증 완료나 전문가 최종 승인을
의미하지 않는다.

## 1~3. 참조 단위 전수 비교, 124건 개별 식별, 차집합/교집합 검증

도구: `integration_platform/tools/r5_gemini_exception_delta_audit.py`
(신규, 6개 테스트로 고정). R5-D의 GEMINI 크로스체크 샤드 3개
(`GEMINI_PAGE_CROSSCHECK_{0_15,15_30,30_38}_V1.json`)에서 개별 예외 레코드
**351건 전수**를 추출하고, 각 레코드를 다음과 동일한 (queue_id, owner_kind,
owner_id, ref_index) 키로 실제 재실행 결과와 정합했다.

검증 결과(`GEMINI_EXCEPTION_DELTA_AUDIT_V1.json`):

| 항목 | 값 |
|---|---|
| 기존 예외 레코드(A) | 351 |
| 해소된 레코드(A∩¬B의 여집합, 즉 A−B) | **124** |
| 잔존 예외(A∩B) | 227 |
| 실제 잔존 예외 전체(B) | 227 |
| A에 없던 신규 예외(B−A) | **0** |
| 순감소(351−227) | 124 |

`net_decrease(124) == len(resolved_set)(124)`이고 `B−A = ∅`이므로
**집합 연산이 수학적으로 완전히 정합**한다(`set_math_consistent: true`).
원본 JSON 바이트 대조(`source_bytes_verified`)도 351건 전수 True — 샤드 기록과
실제 Gemini `review.json` 원문 사이에 전사 오류(transcription error)는 없다.

### 124건 근본 원인 (근본 원인 조사, 추측이 아닌 재도출)

R5-D 샤드와 E2B가 사용한 중립 census/supplement pin은 **완전히 동일한 blob**
(`base_blob`/`supplement_blob`이 manifest의 pin과 바이트 단위로 일치)이다.
즉 "나중에 데이터가 보강되어 해소됐다"는 설명은 성립하지 않는다. 실제 원인은
**정의(logic) 차이**다:

- R5-D의 `NUMERIC_CANDIDATE_CONFLICT`/`PHYSICAL_PAGE_NOT_DECLARED`는 두 신호를
  함께 사용했다: (a) 인쇄 페이지 번호가 중립 census에서 물리 페이지 1개로
  유일하게 해석되는가, **그리고** (b) 모델이 스스로 선언한 `pdf_pages`가 그
  해석된 물리 페이지와 일치하는가.
- `r5_page_resolver.resolve_reference`는 (a)만 검사한다. `pdf_pages`는
  `original_pdf_pages`로만 보존되고 **검사에 전혀 사용되지 않는다.**
- 124건 전부 `genuine_numeric_issue_in_old_data = False` — 즉 (a)는 모두
  충족했고, 전적으로 (b) 신호가 현재 코드에 없어서 해소된 것이다.
- 기존 상태(old_status)별 분해: `NUMERIC_CANDIDATE_CONFLICT` 78/81건,
  `PHYSICAL_PAGE_NOT_DECLARED` 46/49건 해소. 나머지 `MATCH_AMBIGUOUS_LABEL`(50)과
  `UNOBSERVED_OR_FORM_LABEL`(171)은 전건 변동 없음 — 이들은 (a) 기준으로도
  genuine하게 모호/미관측이므로 당연히 그대로 예외로 남는다.
- 이 78/49라는 숫자는 **R5-E1**(`CROSS_MODEL_EXCEPTION_TRIAGE_AND_ADAPTER_SUMMARY_V1.json`)이
  코드 실행 전에 이미 `EXTRA_SUMMARY_PAGE_EXPLAINS_NUMERIC_DIFFERENCE: 78`,
  `GENERATE_NUMERIC_CANDIDATES_AND_SECTION_REVIEW: 49`로 분류해 둔 것과 정확히
  일치한다. E2C는 R5-E1의 분류가 **코드 실행으로 실증**됨을 레퍼런스 단위까지
  내려가 확인한 것이다 (E2B 보고서가 "추가 요약 페이지 설명"을 가설로만
  제시했던 것과 달리, 여기서는 각 레코드의 `candidates`/`pdf_pages` 필드를
  직접 재도출하여 **매 건 정확히** 분류했다).

## 4. 8개 사건 검토 패키지 신규 버전 재생성

도구: `integration_platform/tools/r5_gemini_review_package_v2.py` (신규, 3개
테스트). R5-E1의 `GEMINI_PAGE_EXCEPTION_TRIAGE_V1.json`에서 8개 큐
(ROOT-001/004/005/011/012/021/022/025)의 레코드 **170건**을 필터링하고,
원본 필드(`route`, `reason`, `candidates`, `decision`, `semantic_verified`,
`eligible`)는 **전부 그대로 보존**한 채 `actual_adapter_status_e2c`와
`resolved_under_current_adapter` 필드만 추가했다.

결과(`GEMINI_PAGE_EXCEPTION_TRIAGE_V2_E2C_8QUEUE_OVERLAY.json`):

| 큐 | 전체 | 현재 코드로 해소 |
|---|---|---|
| ROOT-001 | 21 | 21 |
| ROOT-004 | 49 | 46 |
| ROOT-005 | 30 | 9 |
| ROOT-011 | 1 | 1 |
| ROOT-012 | 23 | 1 |
| ROOT-021 | 22 | 22 |
| ROOT-022 | 10 | 10 |
| ROOT-025 | 14 | 14 |
| **합계** | **170** | **124** |

모든 레코드에서 `decision: null`, `semantic_verified: false`를 자동 테스트로
강제 확인(`assert`) — 기존 V1의 보류 상태를 그대로 유지한다.

## 5. R5-D/R5-E1 산출물 보존 확인

다음 파일은 **읽기만 했으며 일체 수정하지 않았다** (git diff로 확인 가능):
`CROSS_MODEL_PAGE_CONSISTENCY_SUMMARY_V1.json`,
`CROSS_MODEL_EXCEPTION_TRIAGE_AND_ADAPTER_SUMMARY_V1.json`,
`GEMINI_PAGE_EXCEPTION_TRIAGE_V1.json`, `CHATGPT_PAGE_EXCEPTION_TRIAGE_V1.json`,
`GEMINI_PAGE_CROSSCHECK_*_V1.json` 6개 샤드. 신규 결과는 전부 별도 파일
(`*_V2_E2C_*`, `*_DELTA_AUDIT_V1*`)로만 추가했다.

## 6. 구조적 해소 ≠ 의미적 검증 완료

124건 전부 `semantic_verified: false`, `eligible: false`, `decision: null`로
유지된다. 오히려 이 124건은 **모델 자체 선언 pdf_pages와 census 해석이
불일치**한다는 미해결 신호를 안고 있으므로, "현재 코드가 더 이상 플래그하지
않는다"는 사실이 "검토가 불필요하다"를 의미하지 않음을 모든 산출물에
명시했다(`RAW_JSON_REPLAY_EXECUTION_SUMMARY_V1.json`, V2 overlay의 `note` 필드,
PROGRESS.json `c10_pre_r5_e2c_semantic_verification_excluded: false`).

## 7. 80 / 227 / 124 집계 범위 정의

| 모델 | 수치 | 정확한 정의 |
|---|---|---|
| CHATGPT | 80 | 정규화된 `ATTRIBUTE_ROLES` 항목의 `source_refs`(38건) 중 중립 census에서 물리 페이지 1개로 유일 해석되지 않는 건수. `pdf_pages` 필드 자체가 없어 자기일치성 검사 대상이 아님. |
| GEMINI | 227 | `facts`+`attributes`의 `source_refs`(38건) 중 동일 기준(census 유일 해석)으로 미해결인 건수. **R5-D의 351과 범위가 다르다** — pdf_pages 자기일치성 신호를 포함하지 않는 더 좁은 정의. |
| CLAUDE | 124 | 동일 기준 적용 결과이며, phase C2에서 이미 모든 비유일 참조에 `manual_locator_candidate` 오버레이가 1:1로 생성되어 있어 구조적으로 overlay 개수와 항상 같다. |

**주의**: 80+227+124=431은 R5-D의 431과 **숫자상 우연**이며, 세 모델에
동일한 정의를 적용한 결과가 아니다(R5-D는 ChatGPT·Gemini만 상호 크로스체크
했고 Claude는 포함되지 않았다). 이 합계를 "검증된 cross-model 총합"으로
인용하지 않는다.

## 8. PROGRESS.json E2A/E2B 이력 분리

`execution_status_history` 객체를 신설하여 E2A(차단으로 기록된 과거 이력,
`RAW_JSON_REPLAY_READINESS_SUMMARY_V1.json`은 그대로 보존), E2B(이번 세션의
실제 실행), E2C(참조 단위 재검증)를 명확히 구분했다. `c10_pre_r5_e2a_*` 필드 중
사실(fact) 필드(`raw_actual_cases_executed`, `full_corpus_execution`)만
실제 값으로 갱신했고, 그 서사적 의미는 `execution_status_history.C10_PRE_R5_E2A`
에 별도로 남겨 "E2A 작성 당시에도 실행되었던 것처럼" 오독되지 않게 했다.

## 9. 회귀시험 및 신규 검증 테스트

명령: `cd integration_platform/tools && python3 -m pytest test_r5_raw_replay.py test_r5_raw_replay_exception_audit.py test_r5_reference_adapter.py test_r5_page_resolver.py test_r5_gemini_exception_delta_audit.py test_r5_gemini_review_package_v2.py -v`

**51/51 PASS** (기존 42 + 신규 9). 전체 로그:
`integration_platform/acceptance/c10_pre_r5/C10_PRE_R5_E2C_EXECUTION_LOG.txt`.

## 10. 전문가 검토용 변경 비교표

- CSV: `integration_platform/acceptance/c10_pre_r5/GEMINI_EXCEPTION_351_TO_227_CHANGE_TABLE.csv` (124행)
- Markdown: `integration_platform/acceptance/c10_pre_r5/GEMINI_EXCEPTION_351_TO_227_CHANGE_TABLE.md`

두 파일은 동일 데이터이며 queue_id/owner/ref_index/printed_pages/
pdf_pages_declared/old_status/new_status/reason/source_path/source_blob/
source_bytes_verified 컬럼을 포함한다.

## 전문가 검토 필요 목록 (임의 확정하지 않음)

1. 리뷰 라우팅용 GEMINI 구조적 예외 수를 227(현재 adapter 범위)로 쓸지,
   124건의 pdf_pages 불일치 신호까지 포함해 쓸지 결정 필요.
2. 227건뿐 아니라 **해소된 124건 전체**에 대한 의미적 검토(제약 6항에 따름).
3. `r5_page_resolver`/`r5_reference_adapter`에 pdf_pages 자기일치성 검사를
   추가할지 여부(원래 R5-D 정의에는 있었음).

## 제약사항 준수

원본 분석 파일 무수정(읽기 전용 `git cat-file blob`만 사용), Track A/B
미접촉, main 미접촉, DB 미반영, approved/eligible/can_ship/
actual_data_import 전부 false 유지, 미실행 테스트의 성공 기록 없음(위
51건 전부 이 세션에서 실행 확인), 구조적 검증과 의미적 검증을 모든 산출물에서
명시적으로 구분.
