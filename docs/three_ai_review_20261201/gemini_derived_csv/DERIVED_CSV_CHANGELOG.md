# 파생 CSV 변경 기록 (Gemini ROOT-014~021, 2026-12-01)
- 원본(`excel_import.csv`, `review.json`)은 수정하지 않았고 이 파일들은 **파생본**이다.
- 변경 1: `rationale` 맨 앞의 `[역할코드] ` 접두만 제거 (8건 x 40행). 본문은 변경 없음.
- 변경 2: JSON `source_refs`가 있고 CSV `source`에 `인쇄쪽`이 없는 행의 `source`를
  `KINS <보고서번호>; <절>(인쇄쪽 p.<쪽>) [<fact_ids>]` 형식으로 재구성. 여러 근거는 절을 `, `로 잇고 쪽은 합쳐 정렬.
- 유지: `source_refs`가 없는 행은 원문 그대로(관련 근거 미확인 등). 그 외 열은 변경 0.
- 검증 결과: `derived_verification.json` (rationale 40/40 일치, review_result 40/40, PDF쪽 범위 이탈 0).
- 한계: 형식 보정이며 의미 재검토·전문가 승인과 무관. eligible_for_three_ai_consensus 불변.
