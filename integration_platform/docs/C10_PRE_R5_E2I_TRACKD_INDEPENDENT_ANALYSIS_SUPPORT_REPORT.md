# Track D: ChatGPT 독립 재분석 지원 도구 보고서 (C10-PRE-R5-E2I)

## 범위 확인

이 세션은 **관리·검증 도구만** 준비했다. 어떤 속성 판정도 생성·추정·대신
작성하지 않았다. 신규 모듈 `integration_platform/trackd/`는 독립 세션
간 결과를 공유하지 않으며, 다른 모델/세션의 산출물을 읽지 않는다
(도구 자체가 읽는 것은 공개된 `metadata.yaml`, `standards/`뿐이다).

## D-1. PDF 확보 여부 및 식별자 목록

`trackd/pdf_inventory.py` — `metadata.yaml`에 이미 기록된 식별자(SHA-256,
페이지수, 출처 확인방식)로 38개 사건 전체 확보 여부를 판정한다.
**결과: 38/38 AVAILABLE**(전부 SHA-256·페이지수 기록 보유). CSV:
`PDF_INVENTORY.csv`. 테스트 8개.

## D-2. 원본 PDF 판본·SHA-256·페이지수 확인 도구

`trackd/pdf_identity_check.py <queue_id> <로컬PDF경로>` — `pypdf`(신규
의존성, stdlib만으로는 신뢰성 있는 페이지수 계산이 어려워 추가)로 실제
SHA-256과 페이지수를 계산해 `metadata.yaml` 등록값과 대조,
`MATCH`/`MISMATCH`/`NOT_REGISTERED` 및 `VERIFIED`/`NOT_VERIFIED`를
보고한다. **이 환경에는 실제 원본 PDF가 없으므로**(`.gitignore`로 커밋
금지) 합성 PDF로만 두 상태(완전 불일치/페이지수만 일치) 경계조건을
검증했다(2개 테스트). 전문가가 로컬 원본으로 실행하면 그대로 재현된다.

## D-3. 사건별 독립 분석 입력 패키지 생성 도구

`trackd/independent_input_package.py <queue_id>` — 사건 식별 정보(발생일·
발전소·호기·분류), 원본 PDF 식별자(자기검증용), 10원칙·40속성 표준
정의만 포함한다. **명시적으로 배제**: `metadata.yaml`의 `analysis`
블록(ChatGPT 기존 candidate/additional/insufficient 목록), `report.md`
(기존 분석 서술문 — 원본이 아니라 분석 산출물), `review_package/*`,
Gemini·Claude의 `review.json`, `fact_ledger.json`/`learning_ledger.json`
(기존 사실추출 계층). 38개 사건 전체에 대해 금지 키 혼입 여부를 자동
검사하는 테스트를 포함한다(6개 테스트, "실제로 analysis 블록이 존재하는데
제대로 제거되는지"까지 확인하는 공허 통과 방지 테스트 포함).

## D-4. ChatGPT 전용 공통 독립 분석 프롬프트 초안

`trackd/prompts/chatgpt_independent_reanalysis_v1.0.md` — **기존
`prompts/independent_ai_review_v1.0.md`(Gemini·Claude가 이미 사용 중인
공통 프롬프트) 본문을 한 글자도 바꾸지 않는다.** 대신 ANALYZER=CHATGPT
지정과 산출물 저장 경로를 Gemini·Claude와 동일한 구조
(`chatgpt/cases/<연도>/<사건>/v1/`)로 지정하는 적용 지침만 추가했다.
이렇게 하면 Track C-1(E2F)에서 발견한 "ChatGPT만 다른 6분류 체계를 써서
매핑이 필요했던" 문제가 **앞으로의 신규 분석에서는 원천적으로 재발하지
않는다** — 처음부터 네이티브 `D/I/A/H/P/N` 스키마로 산출되기 때문이다.

## D-5. 신규 독립 분석 JSON 스키마 호환성 검증 도구

`trackd/schema_compatibility_check.py` — 기존
`standards/independent_ai_review_v1.schema.json`(Gemini·Claude 산출물을
이미 검증하던 스키마)을 `jsonschema` 라이브러리로 그대로 재사용한다
(신규 검증 로직 재작성 없음). **한 가지 확장**: `model.provider` enum에
`"CHATGPT"`를 추가했다(기존 `GEMINI`/`CLAUDE`는 그대로 유효 — 하위
호환). 순수 JSON Schema로 표현 불가능한 교차-항목 제약(40개 코드 중복
금지)만 별도 보강했다. 실제 Gemini·Claude `review.json` 2건으로 **통과**
확인, `approved=true`/`can_ship=true`/잘못된 role 문자/속성 40개 미달/
중복 코드/알 수 없는 queue_id 등 9가지 위반 사례로 **거부** 확인
(테스트 11개).

## D-6. 사건별 분석 진행관리표

`trackd/progress_tracker.py` — 38개 사건마다 PDF 확보, ChatGPT 기존
개별검토/잔여(Track C-1 수치와 정확히 일치: 297/1,223 — 재확인),
Gemini·Claude 완료 여부, **신규 독립 재분석 상태**를 표로 생성한다.
**38/38 전부 `NOT_STARTED`** — 이 저장소에는 아직 신규 분석이 전혀
없으므로 사실대로 보고하며, 어떤 상태도 지어내지 않는다. CSV:
`PROGRESS_TRACKER.csv`. 테스트 6개.

## D-7. 기존 분석과 신규 분석의 버전 관리 및 추적성

`trackd/versioning_check.py` — 신규 분석 산출물 경로 규칙을 강제한다:
`chatgpt/cases/<연도>/<사건ID>/v<N>/<파일>` 형태만 허용하고, 기존
`cases/<사건>/...` 레거시 경로는 **어떤 경우에도 유효한 대상이 아님**
(즉시 거부), 대상 경로가 이미 존재하면 새 버전 번호를 쓰도록 거부
(기존 파일 덮어쓰기 자동 차단). D-4의 프롬프트 지침이 지정한 저장 경로와
정확히 일치한다. 테스트 7개.

## 테스트 결과 (커밋 전 단독 실행)

| 도구 | 테스트 수 |
|---|---|
| D-1 `test_pdf_inventory.py` | 8 |
| D-2 `test_pdf_identity_check.py` | 2 |
| D-3 `test_independent_input_package.py` | 6 |
| D-5 `test_schema_compatibility_check.py` | 11 |
| D-6 `test_progress_tracker.py` | 6 |
| D-7 `test_versioning_check.py` | 7 |
| **합계** | **40** |

전부 PASS. 로그: `trackd_independent_analysis_support/PRECOMMIT_TEST_LOGS.txt`.
`run_local_suite.py`에 6개 항목(`TRACKD-*`) 추가, 커밋 후 공식 전체
회귀로 재확인(후속 보고 참조).

## 신규 의존성

`pypdf>=5.0,<6`(요구사항 2 — 페이지수 신뢰성 계산). `requirements-local.txt`에
추가.

## 신규 독립 재분석이 실제로 수행되지 않았음을 명시

이 세션은 ChatGPT를 대신해 어떤 속성 판정·사유·사실도 생성하지 않았다.
`progress_tracker.py`의 38/38 `NOT_STARTED`가 이를 실행으로 재확인한다.
실제 재분석은 별도의 독립 세션에서, D-4 프롬프트와 D-3 패키지를 사용해
수행되어야 한다.

## 제약사항 준수

독립 분석 원본 무수정(읽기 전용, D-3은 능동적으로 기존 판정·통합결과를
배제), Track A/B 미접촉, main 미접촉, 운영 DB 미반영, 전문가 최종 판정
임의 확정 없음, approved/eligible/can_ship/actual_data_import 전부
false, 신규 분석 결과 임의 생성 없음, 독립 분석 세션 간 결과 미공유
(도구는 세션 간 공유 메커니즘을 전혀 제공하지 않음).
