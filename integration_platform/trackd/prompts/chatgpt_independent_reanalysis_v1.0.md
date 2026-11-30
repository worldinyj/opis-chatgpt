# ChatGPT 독립 재분석 — 공통 프롬프트 적용 지침 V1.0 (Track D-4)

## 배경

`prompts/independent_ai_review_v1.0.md`는 Gemini·Claude에게 이미 적용된
**모델 공통** 독립 분석 프롬프트이며, 그 결과 두 모델은 전부 네이티브
`D/I/A/H/P/N` 역할·`선정/판단보류/미선정` 결과 어휘로 `review.json`을
직접 생성했다(C10-PRE-R5-E2E/E2F에서 전체 3,040건 전수 확인, 예외 0건).

ChatGPT의 기존 분석(`cases/<event>/review_package/ATTRIBUTE_ROLES_V1.json`)은
이 공통 프롬프트가 아니라 **별도의 레거시 프로세스**로 생성되어
`DIRECT_REVIEW_CANDIDATE` 등 6분류 체계를 썼고, 그중 80.5%(1,223/1,520)는
개별 재판정이 아닌 잔여 분류였다(`docs/ATTRIBUTE_ROLE_NORMALIZATION_V1.md`,
Track C-1/E2F에서 확인). 이는 ChatGPT가 이 공통 프롬프트를 받은 적이
없었기 때문으로 보인다.

## 지침: 프롬프트 본문을 바꾸지 않는다

**신규 독립 재분석은 `prompts/independent_ai_review_v1.0.md`를 그대로,
전혀 수정하지 않고 사용한다.** 이 문서는 그 프롬프트를 대체하지 않으며,
ChatGPT 실행 시 적용할 2가지 값만 지정한다 — 이렇게 해야 애초에 Gemini·
Claude와 다른 스키마가 생성되는 문제(C10-PRE-R5-E2F에서 발견한 매핑
모호성)가 **재발하지 않는다.**

| 항목 | 값 |
|---|---|
| `ANALYZER` | `CHATGPT` |
| 산출물 저장 경로 | `chatgpt/cases/<연도>/<EVENT_ID>/v1/`(Gemini·Claude와 동일한 구조, 기존 `cases/<EVENT_ID>/review_package/`가 아님) |

### ChatGPT 사실 ID 규칙

공통 프롬프트의 사실 ID 예시는 Gemini·Claude 실행을 기준으로 작성되어 있다.
이번 ChatGPT 실행에서는 동일한 모델별 접두어 규칙을 적용하여
`facts[].id`를 `CHATGPT-F01`, `CHATGPT-F02` 형식으로 부여한다.
각 속성의 `fact_ids`에는 해당 `facts[].id`를 그대로 참조한다.
출력 스키마도 이 접두어를 허용하도록 보완되어 있다.

산출물 경로를 기존 `cases/<EVENT_ID>/review_package/`가 아닌 **신규
최상위 `chatgpt/` 디렉터리**로 지정하는 것은 Track D-7(버전 관리·추적성)
요건이기도 하다 — 기존 레거시 분석(`ATTRIBUTE_ROLES_V1.json` 등)을 절대
덮어쓰거나 수정하지 않고, Gemini·Claude와 동일한 네이티브 스키마의
완전히 새로운 산출물로 남긴다.

## 공통 프롬프트의 독립성 보호 조항 재확인 (0절, 그대로 적용)

공통 프롬프트 0절은 이미 다음을 명시한다 — ChatGPT 실행 시에도 **예외 없이
그대로 적용**:

> "독립 분석 중 접근 허용 입력은 [원본 PDF, 독립검토양식/중립 사건정보,
> standards/safety_culture_40.json]과 이 프롬프트·출력 스키마뿐이다.
> cases/의 분석보고서·사실/교훈 원장·review_package, index/의 후보 목록,
> 통합 엑셀의 ChatGPT/Gemini/Claude 결과, 다른 모델 폴더 결과는 읽지
> 말라."

이는 정확히 `integration_platform/trackd/independent_input_package.py`(D-3)가
패키지에서 배제하는 항목(기존 `analysis` 블록, `report.md`,
`review_package/*`, 다른 모델의 `review.json`, `fact_ledger.json`/
`learning_ledger.json`)과 일치한다 — D-3 패키지는 이 0절을 재구현한 것이
아니라, 분석자에게 "무엇을 입력받았는지"를 명확한 JSON 형태로 재확인시켜
주는 보조 자료다.

## 입력 패키지 사용법

1. `integration_platform/trackd/pdf_inventory.py`로 38개 사건 중 대상
   사건의 원본 PDF 식별자(SHA-256·페이지수)를 확인한다.
2. 분석자가 로컬에 보유한 원본 PDF로
   `integration_platform/trackd/pdf_identity_check.py <queue_id> <pdf경로>`를
   실행해 `VERIFIED` 상태를 확인한다. `NOT_VERIFIED`면 분석을 진행하지
   않는다(공통 프롬프트 0절 "STOP_INPUT_REQUIRED"와 동일 원칙).
3. `integration_platform/trackd/independent_input_package.py <queue_id>`로
   사건 식별 정보·40속성 표준 정의를 받는다(사건의 실제 내용은 포함하지
   않음 — 원본 PDF를 직접 읽어야 한다).
4. 공통 프롬프트(`prompts/independent_ai_review_v1.0.md`)를 ANALYZER=CHATGPT로
   적용해 분석을 수행한다.
5. 결과 `review.json`은 저장 전에
   `integration_platform/trackd/schema_compatibility_check.py`로 검증한다(D-5).

## 제약

이 문서와 위 도구들은 분석을 생성하지 않는다. 실제 재분석은 별도의
독립 세션에서 수행하며, 이 세션(Claude Code)은 ChatGPT를 대신해 어떤
판정도 생성하지 않는다.
