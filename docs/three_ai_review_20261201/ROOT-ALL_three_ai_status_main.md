# 3-AI 저장·INTAKE 현황 (origin/main 기준, 2026-12-01)

## 요약
- **ChatGPT baseline:** 38건 (1,520행, 동결본). 단, 독립 분석본(review.json)은 ROOT-001만 확인됨.
- **Gemini 저장 38/38:** PENDING_INTEGRATION 29, HOLD 9 (014~021, 004). 해시검증 37, 미확인 1(ROOT-004).
- **Claude 저장 38/38:** 전부 HOLD, 전부 `PDF_READ_HASH_UNAVAILABLE`(제출 당시 해시 미확인).
- **eligible_for_three_ai_consensus:** Gemini·Claude 모두 38건 false.

## 정정
이전에 "Claude 저장 11건"이라고 한 것은 **틀렸습니다.** 작업 브랜치 `develop/integration-platform`이 `main`보다 4커밋 뒤처져(Claude 27건 import 포함) 11건만 보였고, `origin/main`에는 38건이 모두 있습니다. 같은 브랜치에는 main에 없는 233커밋이 앞서 있어, 합치기 전까지 두 가닥입니다.

## 결과가 의미하는 것
- 오늘 만든 PDF 해시 검증(38/38 일치)은 **Claude 38건의 '해시 미확인' 공백을 사후 확인으로 메우는 자료**로 그대로 유효합니다.
- ROOT-004만 Gemini·Claude 양쪽 모두 해시 미확인입니다.
- 3-AI 합의 후보로 올리려면 INTAKE 보강과 독립성 점검이 필요하며, 통합 담당자 결정 사항입니다.

건별 표는 `ROOT-ALL_three_ai_status_main.csv`.
