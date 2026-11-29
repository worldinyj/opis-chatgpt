# GEMINI 351건 pdf_pages 자기일치성 분류 (C10-PRE-R5-E2D)

E2C에서 재실행으로 227건으로 줄어든 것으로 확인된 GEMINI 구조적 예외 351건 전수에 신규 pdf_pages 자기일치성 검사(`r5_pdf_consistency.py`)를 적용한 결과. 인쇄 페이지 해석 가능성(printed_page_status)과 pdf_pages 자기일치성(pdf_consistency_status)은 서로 독립적인 검증 항목이며 하나의 상태로 합치지 않았다.

## 요약: 351건의 완전한 3분할 (중복/누락 없음)

| pdf_consistency_status | 건수 | 의미 |
|---|---|---|
| MATCH | 78 | 인쇄 페이지가 유일하게 해석되고, 모델이 선언한 pdf_pages가 그 물리 페이지를 포함(추가 페이지 허용) |
| NOT_DECLARED | 46 | 인쇄 페이지는 유일하게 해석되지만 모델이 pdf_pages를 선언하지 않음(빈 배열) |
| UNVERIFIABLE | 227 | 인쇄 페이지 해석 자체가 미확정(모호/미관측)이라 자기일치성 판정 불가 |
| **합계** | **351** | 351건과 정확히 일치, 중복 집계 없음(True) |

**전체 GEMINI 1,853개 참조 중 MISMATCH 또는 AMBIGUOUS(실제 자기불일치)는 0건** — 즉 어디에도 모델 자체 선언 pdf_pages와 중립 census 해석이 실제로 충돌하는 경우는 없었다. 다만 이는 구조적 일치 여부일 뿐 의미적 정확성을 보장하지 않으며, MATCH/NOT_DECLARED 전건은 여전히 `semantic_verified: false`로 유지된다.

## 351건 전체 분류 상세

| queue_id | owner | ref_index | printed_page_status | pdf_consistency_status | reason |
|---|---|---|---|---|---|
| ROOT-001 | ATTRIBUTE:CL1 | 1 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-001 | ATTRIBUTE:CL2 | 2 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-001 | ATTRIBUTE:CL4 | 1 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-001 | ATTRIBUTE:CL4 | 2 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-001 | ATTRIBUTE:CO3 | 2 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-001 | ATTRIBUTE:LA2 | 3 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-001 | ATTRIBUTE:LA5 | 1 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-001 | ATTRIBUTE:LA7 | 1 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-001 | ATTRIBUTE:LA7 | 3 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-001 | ATTRIBUTE:PI1 | 2 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-001 | ATTRIBUTE:QA2 | 1 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-001 | ATTRIBUTE:QA4 | 2 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-001 | ATTRIBUTE:WP1 | 2 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-001 | ATTRIBUTE:WP2 | 0 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-001 | ATTRIBUTE:WP3 | 2 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-001 | ATTRIBUTE:WP4 | 4 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-001 | FACT:GEMINI-F01 | 0 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-001 | FACT:GEMINI-F07 | 0 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-001 | FACT:GEMINI-F08 | 0 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-001 | FACT:GEMINI-F13 | 0 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-001 | FACT:GEMINI-F14 | 0 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-004 | ATTRIBUTE:CL1 | 0 | ALL_UNIQUE_CANDIDATES | NOT_DECLARED | pdf_pages is empty/null for this reference |
| ROOT-004 | ATTRIBUTE:CL2 | 0 | ALL_UNIQUE_CANDIDATES | NOT_DECLARED | pdf_pages is empty/null for this reference |
| ROOT-004 | ATTRIBUTE:CL3 | 0 | ALL_UNIQUE_CANDIDATES | NOT_DECLARED | pdf_pages is empty/null for this reference |
| ROOT-004 | ATTRIBUTE:CL4 | 0 | ALL_UNIQUE_CANDIDATES | NOT_DECLARED | pdf_pages is empty/null for this reference |
| ROOT-004 | ATTRIBUTE:CO1 | 0 | ALL_UNIQUE_CANDIDATES | NOT_DECLARED | pdf_pages is empty/null for this reference |
| ROOT-004 | ATTRIBUTE:CO3 | 0 | ALL_UNIQUE_CANDIDATES | NOT_DECLARED | pdf_pages is empty/null for this reference |
| ROOT-004 | ATTRIBUTE:DM1 | 0 | ALL_UNIQUE_CANDIDATES | NOT_DECLARED | pdf_pages is empty/null for this reference |
| ROOT-004 | ATTRIBUTE:DM2 | 0 | ALL_UNIQUE_CANDIDATES | NOT_DECLARED | pdf_pages is empty/null for this reference |
| ROOT-004 | ATTRIBUTE:DM3 | 0 | ALL_UNIQUE_CANDIDATES | NOT_DECLARED | pdf_pages is empty/null for this reference |
| ROOT-004 | ATTRIBUTE:LA1 | 0 | ALL_UNIQUE_CANDIDATES | NOT_DECLARED | pdf_pages is empty/null for this reference |
| ROOT-004 | ATTRIBUTE:LA4 | 0 | ALL_UNIQUE_CANDIDATES | NOT_DECLARED | pdf_pages is empty/null for this reference |
| ROOT-004 | ATTRIBUTE:LA5 | 0 | ALL_UNIQUE_CANDIDATES | NOT_DECLARED | pdf_pages is empty/null for this reference |
| ROOT-004 | ATTRIBUTE:LA6 | 0 | ALL_UNIQUE_CANDIDATES | NOT_DECLARED | pdf_pages is empty/null for this reference |
| ROOT-004 | ATTRIBUTE:LA7 | 0 | ALL_UNIQUE_CANDIDATES | NOT_DECLARED | pdf_pages is empty/null for this reference |
| ROOT-004 | ATTRIBUTE:LA8 | 0 | ALL_UNIQUE_CANDIDATES | NOT_DECLARED | pdf_pages is empty/null for this reference |
| ROOT-004 | ATTRIBUTE:PA1 | 0 | ALL_UNIQUE_CANDIDATES | NOT_DECLARED | pdf_pages is empty/null for this reference |
| ROOT-004 | ATTRIBUTE:PA2 | 0 | ALL_UNIQUE_CANDIDATES | NOT_DECLARED | pdf_pages is empty/null for this reference |
| ROOT-004 | ATTRIBUTE:PA3 | 0 | ALL_UNIQUE_CANDIDATES | NOT_DECLARED | pdf_pages is empty/null for this reference |
| ROOT-004 | ATTRIBUTE:PI1 | 0 | ALL_UNIQUE_CANDIDATES | NOT_DECLARED | pdf_pages is empty/null for this reference |
| ROOT-004 | ATTRIBUTE:PI2 | 0 | ALL_UNIQUE_CANDIDATES | NOT_DECLARED | pdf_pages is empty/null for this reference |
| ROOT-004 | ATTRIBUTE:PI3 | 0 | ALL_UNIQUE_CANDIDATES | NOT_DECLARED | pdf_pages is empty/null for this reference |
| ROOT-004 | ATTRIBUTE:PI4 | 0 | ALL_UNIQUE_CANDIDATES | NOT_DECLARED | pdf_pages is empty/null for this reference |
| ROOT-004 | ATTRIBUTE:QA1 | 0 | ALL_UNIQUE_CANDIDATES | NOT_DECLARED | pdf_pages is empty/null for this reference |
| ROOT-004 | ATTRIBUTE:QA2 | 0 | ALL_UNIQUE_CANDIDATES | NOT_DECLARED | pdf_pages is empty/null for this reference |
| ROOT-004 | ATTRIBUTE:QA3 | 0 | ALL_UNIQUE_CANDIDATES | NOT_DECLARED | pdf_pages is empty/null for this reference |
| ROOT-004 | ATTRIBUTE:QA4 | 0 | ALL_UNIQUE_CANDIDATES | NOT_DECLARED | pdf_pages is empty/null for this reference |
| ROOT-004 | ATTRIBUTE:WP1 | 0 | ALL_UNIQUE_CANDIDATES | NOT_DECLARED | pdf_pages is empty/null for this reference |
| ROOT-004 | ATTRIBUTE:WP2 | 0 | ALL_UNIQUE_CANDIDATES | NOT_DECLARED | pdf_pages is empty/null for this reference |
| ROOT-004 | ATTRIBUTE:WP3 | 0 | ALL_UNIQUE_CANDIDATES | NOT_DECLARED | pdf_pages is empty/null for this reference |
| ROOT-004 | ATTRIBUTE:WP4 | 0 | ALL_UNIQUE_CANDIDATES | NOT_DECLARED | pdf_pages is empty/null for this reference |
| ROOT-004 | FACT:GEMINI-F01 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-004 | FACT:GEMINI-F02 | 0 | ALL_UNIQUE_CANDIDATES | NOT_DECLARED | pdf_pages is empty/null for this reference |
| ROOT-004 | FACT:GEMINI-F03 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-004 | FACT:GEMINI-F04 | 0 | ALL_UNIQUE_CANDIDATES | NOT_DECLARED | pdf_pages is empty/null for this reference |
| ROOT-004 | FACT:GEMINI-F05 | 0 | ALL_UNIQUE_CANDIDATES | NOT_DECLARED | pdf_pages is empty/null for this reference |
| ROOT-004 | FACT:GEMINI-F06 | 0 | ALL_UNIQUE_CANDIDATES | NOT_DECLARED | pdf_pages is empty/null for this reference |
| ROOT-004 | FACT:GEMINI-F07 | 0 | ALL_UNIQUE_CANDIDATES | NOT_DECLARED | pdf_pages is empty/null for this reference |
| ROOT-004 | FACT:GEMINI-F08 | 0 | ALL_UNIQUE_CANDIDATES | NOT_DECLARED | pdf_pages is empty/null for this reference |
| ROOT-004 | FACT:GEMINI-F09 | 0 | ALL_UNIQUE_CANDIDATES | NOT_DECLARED | pdf_pages is empty/null for this reference |
| ROOT-004 | FACT:GEMINI-F10 | 0 | ALL_UNIQUE_CANDIDATES | NOT_DECLARED | pdf_pages is empty/null for this reference |
| ROOT-004 | FACT:GEMINI-F11 | 0 | ALL_UNIQUE_CANDIDATES | NOT_DECLARED | pdf_pages is empty/null for this reference |
| ROOT-004 | FACT:GEMINI-F12 | 0 | ALL_UNIQUE_CANDIDATES | NOT_DECLARED | pdf_pages is empty/null for this reference |
| ROOT-004 | FACT:GEMINI-F13 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-004 | FACT:GEMINI-F14 | 0 | ALL_UNIQUE_CANDIDATES | NOT_DECLARED | pdf_pages is empty/null for this reference |
| ROOT-004 | FACT:GEMINI-F15 | 0 | ALL_UNIQUE_CANDIDATES | NOT_DECLARED | pdf_pages is empty/null for this reference |
| ROOT-004 | FACT:GEMINI-F16 | 0 | ALL_UNIQUE_CANDIDATES | NOT_DECLARED | pdf_pages is empty/null for this reference |
| ROOT-004 | FACT:GEMINI-F17 | 0 | ALL_UNIQUE_CANDIDATES | NOT_DECLARED | pdf_pages is empty/null for this reference |
| ROOT-004 | FACT:GEMINI-F18 | 0 | ALL_UNIQUE_CANDIDATES | NOT_DECLARED | pdf_pages is empty/null for this reference |
| ROOT-004 | FACT:GEMINI-F19 | 0 | ALL_UNIQUE_CANDIDATES | NOT_DECLARED | pdf_pages is empty/null for this reference |
| ROOT-005 | ATTRIBUTE:CL1 | 0 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-005 | ATTRIBUTE:CO1 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-005 | ATTRIBUTE:CO1 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-005 | ATTRIBUTE:DM2 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-005 | ATTRIBUTE:LA5 | 2 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-005 | ATTRIBUTE:PA2 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-005 | ATTRIBUTE:PA3 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-005 | ATTRIBUTE:PA3 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-005 | ATTRIBUTE:PI1 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-005 | ATTRIBUTE:PI2 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-005 | ATTRIBUTE:PI3 | 1 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-005 | ATTRIBUTE:PI4 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-005 | ATTRIBUTE:QA1 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-005 | ATTRIBUTE:QA2 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-005 | ATTRIBUTE:QA3 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-005 | ATTRIBUTE:QA4 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-005 | ATTRIBUTE:WP1 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-005 | ATTRIBUTE:WP1 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-005 | ATTRIBUTE:WP2 | 0 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-005 | ATTRIBUTE:WP2 | 2 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-005 | ATTRIBUTE:WP3 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-005 | ATTRIBUTE:WP3 | 3 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-005 | ATTRIBUTE:WP4 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-005 | FACT:GEMINI-F01 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-005 | FACT:GEMINI-F03 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-005 | FACT:GEMINI-F04 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-005 | FACT:GEMINI-F05 | 0 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-005 | FACT:GEMINI-F07 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-005 | FACT:GEMINI-F12 | 0 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-005 | FACT:GEMINI-F13 | 0 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-011 | FACT:GEMINI-F01 | 0 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-012 | ATTRIBUTE:CL1 | 2 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-012 | ATTRIBUTE:CL2 | 3 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-012 | ATTRIBUTE:CL3 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-012 | ATTRIBUTE:CL4 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-012 | ATTRIBUTE:DM1 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-012 | ATTRIBUTE:DM3 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-012 | ATTRIBUTE:LA2 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-012 | ATTRIBUTE:LA6 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-012 | ATTRIBUTE:PA1 | 2 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-012 | ATTRIBUTE:PA3 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-012 | ATTRIBUTE:PI2 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-012 | ATTRIBUTE:QA2 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-012 | ATTRIBUTE:QA3 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-012 | ATTRIBUTE:WP1 | 3 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-012 | ATTRIBUTE:WP2 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-012 | ATTRIBUTE:WP2 | 2 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-012 | ATTRIBUTE:WP3 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-012 | ATTRIBUTE:WP4 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-012 | ATTRIBUTE:WP4 | 2 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-012 | FACT:GEMINI-F01 | 0 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-012 | FACT:GEMINI-F04 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-012 | FACT:GEMINI-F10 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-012 | FACT:GEMINI-F11 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-015 | ATTRIBUTE:CL2 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-015 | ATTRIBUTE:CO2 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-015 | ATTRIBUTE:DM1 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-015 | ATTRIBUTE:DM1 | 2 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-015 | ATTRIBUTE:DM2 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-015 | ATTRIBUTE:LA1 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-015 | ATTRIBUTE:LA1 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-015 | ATTRIBUTE:LA7 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-015 | ATTRIBUTE:LA7 | 2 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-015 | ATTRIBUTE:PA1 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-015 | ATTRIBUTE:PA1 | 2 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-015 | ATTRIBUTE:PA2 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-015 | ATTRIBUTE:PI1 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-015 | ATTRIBUTE:PI2 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-015 | ATTRIBUTE:PI4 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-015 | ATTRIBUTE:QA1 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-015 | ATTRIBUTE:QA2 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-015 | ATTRIBUTE:QA3 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-015 | ATTRIBUTE:WP1 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-015 | ATTRIBUTE:WP1 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-015 | ATTRIBUTE:WP3 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-015 | ATTRIBUTE:WP3 | 2 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-015 | ATTRIBUTE:WP4 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-015 | FACT:GEMINI-F01 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-015 | FACT:GEMINI-F02 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-015 | FACT:GEMINI-F03 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-015 | FACT:GEMINI-F07 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-017 | ATTRIBUTE:CL1 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-017 | ATTRIBUTE:CL1 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-017 | ATTRIBUTE:CL2 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-017 | ATTRIBUTE:CL2 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-017 | ATTRIBUTE:CL4 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-017 | ATTRIBUTE:DM1 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-017 | ATTRIBUTE:DM1 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-017 | ATTRIBUTE:LA5 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-017 | ATTRIBUTE:LA7 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-017 | ATTRIBUTE:LA7 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-017 | ATTRIBUTE:PA1 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-017 | ATTRIBUTE:PA1 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-017 | ATTRIBUTE:PA2 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-017 | ATTRIBUTE:PI1 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-017 | ATTRIBUTE:PI2 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-017 | ATTRIBUTE:PI4 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-017 | ATTRIBUTE:QA1 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-017 | ATTRIBUTE:QA2 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-017 | ATTRIBUTE:QA3 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-017 | ATTRIBUTE:QA4 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-017 | ATTRIBUTE:WP1 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-017 | ATTRIBUTE:WP1 | 3 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-017 | ATTRIBUTE:WP3 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-017 | ATTRIBUTE:WP3 | 3 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-017 | FACT:GEMINI-F01 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-017 | FACT:GEMINI-F02 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-017 | FACT:GEMINI-F06 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-021 | ATTRIBUTE:CL4 | 0 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-021 | ATTRIBUTE:DM1 | 2 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-021 | ATTRIBUTE:DM2 | 0 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-021 | ATTRIBUTE:DM2 | 1 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-021 | ATTRIBUTE:LA2 | 1 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-021 | ATTRIBUTE:LA5 | 1 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-021 | ATTRIBUTE:PA1 | 2 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-021 | ATTRIBUTE:PA2 | 0 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-021 | ATTRIBUTE:PI1 | 0 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-021 | ATTRIBUTE:PI1 | 1 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-021 | ATTRIBUTE:QA1 | 0 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-021 | ATTRIBUTE:QA2 | 0 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-021 | ATTRIBUTE:QA2 | 1 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-021 | ATTRIBUTE:QA3 | 0 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-021 | ATTRIBUTE:QA4 | 0 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-021 | ATTRIBUTE:WP1 | 0 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-021 | ATTRIBUTE:WP2 | 0 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-021 | ATTRIBUTE:WP4 | 0 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-021 | FACT:GEMINI-F01 | 0 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-021 | FACT:GEMINI-F02 | 0 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-021 | FACT:GEMINI-F07 | 0 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-021 | FACT:GEMINI-F08 | 0 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-022 | ATTRIBUTE:CL1 | 1 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-022 | ATTRIBUTE:CL4 | 2 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-022 | ATTRIBUTE:CO1 | 1 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-022 | ATTRIBUTE:LA1 | 2 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-022 | ATTRIBUTE:PA3 | 1 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-022 | ATTRIBUTE:WP2 | 1 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-022 | ATTRIBUTE:WP3 | 2 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-022 | FACT:GEMINI-F01 | 0 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-022 | FACT:GEMINI-F07 | 0 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-022 | FACT:GEMINI-F08 | 0 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-025 | ATTRIBUTE:CL4 | 1 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-025 | ATTRIBUTE:CO1 | 2 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-025 | ATTRIBUTE:DM1 | 1 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-025 | ATTRIBUTE:DM1 | 2 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-025 | ATTRIBUTE:LA1 | 1 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-025 | ATTRIBUTE:LA6 | 1 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-025 | ATTRIBUTE:PA1 | 2 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-025 | ATTRIBUTE:PA2 | 2 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-025 | ATTRIBUTE:QA1 | 2 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-025 | ATTRIBUTE:WP3 | 2 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-025 | ATTRIBUTE:WP4 | 2 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-025 | FACT:GEMINI-F01 | 0 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-025 | FACT:GEMINI-F04 | 0 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-025 | FACT:GEMINI-F06 | 0 | ALL_UNIQUE_CANDIDATES | MATCH | every resolved physical page is present in declared pdf_pages (extra declared pages allowed) |
| ROOT-029 | ATTRIBUTE:DM2 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-029 | ATTRIBUTE:QA1 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-029 | ATTRIBUTE:WP4 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-029 | FACT:GEMINI-F01 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-029 | FACT:GEMINI-F05 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-032 | ATTRIBUTE:DM2 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-032 | ATTRIBUTE:DM2 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-032 | ATTRIBUTE:PI1 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-032 | ATTRIBUTE:PI1 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-032 | ATTRIBUTE:PI2 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-032 | ATTRIBUTE:PI2 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-032 | ATTRIBUTE:PI2 | 2 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-032 | ATTRIBUTE:QA1 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-032 | ATTRIBUTE:QA1 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-032 | ATTRIBUTE:WP1 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-032 | ATTRIBUTE:WP2 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-032 | ATTRIBUTE:WP2 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-032 | ATTRIBUTE:WP4 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-032 | FACT:GEMINI-F01 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-032 | FACT:GEMINI-F02 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-032 | FACT:GEMINI-F03 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-032 | FACT:GEMINI-F04 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-032 | FACT:GEMINI-F05 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-032 | FACT:GEMINI-F06 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-033 | ATTRIBUTE:DM2 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-033 | ATTRIBUTE:DM2 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-033 | ATTRIBUTE:PI1 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-033 | ATTRIBUTE:PI2 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-033 | ATTRIBUTE:PI2 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-033 | ATTRIBUTE:WP2 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-033 | ATTRIBUTE:WP2 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-033 | ATTRIBUTE:WP4 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-033 | ATTRIBUTE:WP4 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-033 | FACT:GEMINI-F01 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-033 | FACT:GEMINI-F02 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-033 | FACT:GEMINI-F03 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-033 | FACT:GEMINI-F04 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-033 | FACT:GEMINI-F05 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-034 | ATTRIBUTE:CL4 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-034 | ATTRIBUTE:CL4 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-034 | ATTRIBUTE:DM1 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-034 | ATTRIBUTE:DM1 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-034 | ATTRIBUTE:DM2 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-034 | ATTRIBUTE:DM2 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-034 | ATTRIBUTE:DM2 | 2 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-034 | ATTRIBUTE:PA2 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-034 | ATTRIBUTE:PA2 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-034 | ATTRIBUTE:PA2 | 2 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-034 | ATTRIBUTE:PI1 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-034 | ATTRIBUTE:PI1 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-034 | ATTRIBUTE:QA1 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-034 | ATTRIBUTE:QA1 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-034 | ATTRIBUTE:QA2 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-034 | ATTRIBUTE:QA2 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-034 | ATTRIBUTE:QA3 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-034 | ATTRIBUTE:WP1 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-034 | ATTRIBUTE:WP1 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-034 | ATTRIBUTE:WP3 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-034 | ATTRIBUTE:WP3 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-034 | ATTRIBUTE:WP4 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-034 | FACT:GEMINI-F01 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-034 | FACT:GEMINI-F02 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-034 | FACT:GEMINI-F03 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-034 | FACT:GEMINI-F04 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-035 | ATTRIBUTE:CL1 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-035 | ATTRIBUTE:CL4 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-035 | ATTRIBUTE:DM2 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-035 | ATTRIBUTE:DM2 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-035 | ATTRIBUTE:PA1 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-035 | ATTRIBUTE:PA2 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-035 | ATTRIBUTE:PI2 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-035 | ATTRIBUTE:PI2 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-035 | ATTRIBUTE:QA1 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-035 | ATTRIBUTE:QA1 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-035 | ATTRIBUTE:QA2 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-035 | ATTRIBUTE:WP1 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-035 | ATTRIBUTE:WP1 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-035 | ATTRIBUTE:WP2 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-035 | ATTRIBUTE:WP2 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-035 | ATTRIBUTE:WP3 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-035 | FACT:GEMINI-F01 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-035 | FACT:GEMINI-F02 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-035 | FACT:GEMINI-F03 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-036 | ATTRIBUTE:DM2 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-036 | ATTRIBUTE:LA2 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-036 | ATTRIBUTE:LA2 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-036 | ATTRIBUTE:PA1 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-036 | ATTRIBUTE:PA2 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-036 | ATTRIBUTE:PA2 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-036 | ATTRIBUTE:PI1 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-036 | ATTRIBUTE:PI1 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-036 | ATTRIBUTE:QA1 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-036 | ATTRIBUTE:QA1 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-036 | ATTRIBUTE:QA2 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-036 | ATTRIBUTE:QA2 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-036 | ATTRIBUTE:QA3 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-036 | ATTRIBUTE:QA3 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-036 | ATTRIBUTE:QA4 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-036 | ATTRIBUTE:WP1 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-036 | ATTRIBUTE:WP1 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-036 | ATTRIBUTE:WP2 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-036 | ATTRIBUTE:WP2 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-036 | ATTRIBUTE:WP3 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-036 | ATTRIBUTE:WP3 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-036 | FACT:GEMINI-F01 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-036 | FACT:GEMINI-F02 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-036 | FACT:GEMINI-F03 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-037 | ATTRIBUTE:CL4 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-037 | ATTRIBUTE:CL4 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-037 | ATTRIBUTE:DM2 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-037 | ATTRIBUTE:DM2 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-037 | ATTRIBUTE:PI4 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-037 | ATTRIBUTE:PI4 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-037 | ATTRIBUTE:WP1 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-037 | ATTRIBUTE:WP1 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-037 | ATTRIBUTE:WP2 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-037 | ATTRIBUTE:WP2 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-037 | ATTRIBUTE:WP3 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-037 | ATTRIBUTE:WP3 | 1 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-037 | FACT:GEMINI-F01 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-037 | FACT:GEMINI-F02 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-037 | FACT:GEMINI-F03 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-038 | ATTRIBUTE:CO3 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-038 | ATTRIBUTE:CO3 | 2 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-038 | FACT:GEMINI-F01 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-038 | FACT:GEMINI-F17 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
| ROOT-038 | FACT:GEMINI-F19 | 0 | MANUAL_REVIEW_REQUIRED | UNVERIFIABLE | printed-page resolution is MANUAL_REVIEW_REQUIRED; no settled expected physical page to compare against |
