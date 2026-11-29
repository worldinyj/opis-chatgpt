# C10-PRE-R5-E2B: 원본 JSON 114건 실제 재실행 검증 보고서

## 배경과 선행 차단 요인 재확인

직전 세션(E2A)은 `RAW_JSON_REPLAY_MANIFEST_V1.json`(blob `971bf522...`)과 러너
`r5_raw_replay.py`(blob `12e6eb65...`)를 준비했으나, "Local execution
environment cannot resolve github.com (git ls-remote failed)"를 이유로
전체 114건 실행을 보류(NO GO)했다. 이번 세션에서 재확인한 결과:

- `git cat-file -t <pinned ref>` / `git rev-parse --verify <ref>:<path>` 는
  두 pin(`859512721d...`, `fff67302c4...` 등) 모두 **로컬 저장소 자체 히스토리에서
  즉시 해석됨**. 이 pin들은 외부 원격이 아니라 이 저장소의 커밋이다.
- `curl https://github.com`, `curl https://api.github.com/...` 모두 HTTP 200.

즉, 기록된 차단 요인은 **이전 세션 환경의 일시적 제약**이었고 manifest/러너
자체의 결함은 아니었다. 이번 세션 환경에서는 차단되지 않으므로 실제로
실행했다.

## 실제 실행 결과

명령: `python3 integration_platform/tools/r5_raw_replay.py . integration_platform/acceptance/c10_pre_r5/RAW_JSON_REPLAY_MANIFEST_V1.json`

결과(`RAW_JSON_REPLAY_EXECUTION_RECORDS_V1.json`에 114건 전체 레코드 보존):

- `status: REPLAY_EXECUTED_COUNTS_MATCH`
- 처리 건수 114 (CHATGPT 38 + GEMINI 38 + CLAUDE 38) — manifest 요구 커버리지와
  정확히 일치
- 근거 참조(refs) 합계 **4,635** — manifest의 `expected_references` 합계와 일치
- Claude 위치 보정(overlay) 합계 **124** — manifest의 `expected_claude_overlays`
  합계와 일치
- 모든 Git blob은 `git cat-file blob` 원문 바이트의 SHA-1을 직접 재계산하여
  pin과 대조(단순 `rev-parse` 신뢰가 아님)
- `approved/eligible/can_ship/actual_data_import` 전부 `false` 유지

## 테스트 코드와 재현성

신규 테스트:
- `integration_platform/tools/test_r5_raw_replay.py` (9건): 잘못된 blob/비-hex
  ref/경로 탈출/절대경로/비-JSON 경로 거부 확인 + **실제 114건 전수 리플레이를
  수행하는 통합 테스트**(`FullCorpusExecutionTests`) 포함. 이 테스트가 바로 "실제
  실행했다"는 주장의 재현 가능한 증거다.
- `integration_platform/tools/r5_raw_replay_exception_audit.py` +
  `test_r5_raw_replay_exception_audit.py` (5건): 아래 예외 건수 재검증 로직과
  그 회귀 테스트.

실행: `cd integration_platform/tools && python3 -m pytest test_r5_raw_replay.py test_r5_raw_replay_exception_audit.py test_r5_reference_adapter.py test_r5_page_resolver.py -v`
→ **42/42 PASS** (신규 14건 + 기존 28건 회귀 재확인). 전체 로그는
`integration_platform/acceptance/c10_pre_r5/C10_PRE_R5_E2B_EXECUTION_LOG.txt`.

## 431개 예외 항목 추가 검증: GEMINI 수치 불일치 발견

사용자 요청 6/7항에 따라 실제 실행 결과를 C10-PRE-R5-D(`CROSS_MODEL_PAGE_CONSISTENCY_SUMMARY_V1.json`)의
431개 예외와 대조했다. R5-D의 CHATGPT/GEMINI 교차검사는 코드로 재실행 가능한
스크립트가 아니라 별도로 작성된 `*_PAGE_CROSSCHECK_*.json` 샤드였으므로, 이번이
**해당 수치가 실행 코드로 재현되는 최초의 검증**이다.

| 모델 | R5-D 기록 예외 수 | 실제 재실행 예외 수 | 일치 여부 |
|---|---|---|---|
| CHATGPT | 80 | 80 | 일치 |
| GEMINI | 351 | **227** | **불일치 (Δ-124)** |
| CLAUDE | (R5-D 범위 밖, 76건 중 미포함) | 124 (= overlay 수와 동일, 구조적으로 당연) | 해당 없음 |

합계는 80+227+124=431로 R5-D의 431과 **숫자상 우연히 일치**하지만 구성이
다르므로 이 일치를 "원래 수치가 맞았다"는 근거로 쓰지 않는다.

### 근본 원인 조사 (구조적 검증 범위 내)

GEMINI 불일치 8개 큐(ROOT-001/004/005/011/012/021/022/025)를 전수 대조하고
2건을 직접 손으로 재확인했다:

- **ROOT-001**: R5-D는 21건을 `NUMERIC_CANDIDATE_CONFLICT`로 분류했으나, 해당
  이벤트의 최종 pin된 중립 페이지 인덱스(`build_index`)를 직접 열어본 결과
  동일 인쇄 페이지 번호가 2개 이상의 물리 페이지에 매핑된 경우가 **0건**이었다.
  구조적으로 충돌의 근거가 없다.
- **ROOT-004**: R5-D는 49건 전부를 `PHYSICAL_PAGE_NOT_DECLARED`로 분류했으나,
  실제 Gemini review.json 원문에서 `printed_pages`가 null/빈 값인 참조는
  **0건**이었다(46건 단일 후보 해결, 3건만 수동 검토 필요).

다만 이것이 R5-D/R5-E1의 오류를 새로 "발견"한 것은 아니다. **R5-E1 자체가 이미**
`CROSS_MODEL_EXCEPTION_TRIAGE_AND_ADAPTER_SUMMARY_V1.json`에서 81건의 숫자
충돌 중 78건을 `EXTRA_SUMMARY_PAGE_EXPLAINS_NUMERIC_DIFFERENCE`로, 49건의
미기재를 `GENERATE_NUMERIC_CANDIDATES_AND_SECTION_REVIEW`로 선분류해 두었다.
이번 실제 코드 실행은 그 분류가 예측한 대로 최종 보정본(census+supplement)에서
실제로 해소됨을 **처음으로 실행 증거로 확인**한 것이다(78 + 46 ≈ 124).

### 결론과 처리

- GEMINI 예외 건수는 351에서 227로 **수정이 필요함을 구조적으로 확인**했으나,
  이 보정을 C10-PRE-R4 P2/P3 검토 패킷이나 R5-D/E1의 기존 요약 파일에
  **직접 반영하지 않았다**(기존 산출물 불변, 신규 파일로만 추가).
  `requires_expert_review`로 별도 분류하여 PROGRESS.json에 기록했다.
- 승인 상태(approved/eligible/can_ship)는 전혀 변경하지 않았다.

## 제약사항 준수 확인

- ChatGPT/Claude/Gemini 독립 분석 원본(`cases/`, `chatgpt/`, `gemini/`, `claude/`) 무수정 — 전부 `git cat-file blob`을 통한 읽기 전용 접근.
- Track A/B 작업 영역 미열람·미수정.
- `main` 브랜치 미접촉, 작업 브랜치(`develop/integration-platform`)에서만 작업.
- 실제 DB 반영 없음, 전문가 승인 없는 상태 변경 없음.
- 실행하지 않은 테스트를 성공으로 기록하지 않음 — 모든 수치는 위 42건 테스트와
  실행 로그로 재현 가능.
- 구조적 검증(Git 바이트/커버리지/페이지 라벨 해석 가능성)과 의미적 근거 검증
  (인용이 실제로 해당 사실을 지지하는지)을 명확히 구분함 — 본 보고서는 전적으로
  전자에 해당.

## 산출물

- `integration_platform/acceptance/c10_pre_r5/RAW_JSON_REPLAY_EXECUTION_SUMMARY_V1.json`
- `integration_platform/acceptance/c10_pre_r5/RAW_JSON_REPLAY_EXECUTION_RECORDS_V1.json` (114건 전체 레코드)
- `integration_platform/acceptance/c10_pre_r5/C10_PRE_R5_E2B_EXECUTION_LOG.txt`
- `integration_platform/tools/r5_raw_replay_exception_audit.py`
- `integration_platform/tools/test_r5_raw_replay.py`, `test_r5_raw_replay_exception_audit.py`

## 다음 단계

`C10_PRE_R5_E2C_EXPERT_REVIEW_OF_REVISED_GEMINI_EXCEPTION_COUNT` — GEMINI
예외 227건(vs 기존 351건) 수정 여부와 8개 큐의 검토 패킷 재생성 필요성에 대한
전문가 판단이 필요하며, 이 세션은 해당 판단을 임의로 내리지 않고 보류한다.
