# ROOT-001 (250112W2) 3개 모델 교차판정 보고서 v2

- 상태: `CROSS_MODEL_REVIEW_DRAFT_V2` / approved: `false` / can_ship: `false`
- 기준: 각 `review.json`의 `review_result` (D·I=선정, A=판단보류, H·P·N=미선정). 전 모델 role↔result 매핑 불일치 0건 확인.
- v1 대비 정정: 집계 수치는 재계산 결과 동일. ① "전문가 검토 31개"는 0표 20개를 합산한 값이어서 **검토 필수 11개 / 0표 20개**로 분리, ② 표의 `\n` 렌더링 오류 수정.

## 1. 증거 수준

| 모델 | 원본 검증 | 3AI 합의 적격(INTAKE) |
|---|---|---|
| ChatGPT (독립 재분석, 12/1) | SHA-256 일치·35쪽 | 동결본, 저장소 미적재 |
| Gemini | SHA-256 일치·35쪽 | `false` (통합 대기) |
| Claude | **해시·쪽수 미확인** | `false` (타 사건 자료 1건 노출 고지) |

모든 INTAKE가 합의 비적격이므로 **3/3도 자동 확정하지 않고** 원문 근거 확인 후 확정 후보로 둔다.

## 2. 집계

| 구분 | 수 | 코드 |
|---|---:|---|
| 3/3 선정 (합의 후보) | 9 | PA1, QA2, QA3, QA4, DM2, WP1, WP2, WP3, WP4 |
| 2/3 선정 | 6 | PA2, CO1, CO3, LA5, CL1, CL4 |
| 1/3 선정 | 5 | LA7, DM1, DM3, CL2, PI1 |
| 0/3 — 전원 미선정 | 10 | QA1, CO2, CO4, LA3, LA8, WE1, WE3, WE4, CL3, PI2 |
| 0/3 — 보류 포함 | 10 | PA3, LA1, LA2, LA4, LA6, WE2, PI3, PI4, RC1, RC2 |

역할(D/I/A/H/P/N)까지 완전 일치 12/40, 선정 결과 일치 19/40. 3/3 합의 9개 중 역할까지 일치는 QA2·QA4·WP2·WP4(4개)이고 나머지 5개는 D/I 강도만 다르다.

## 3. 전문가 검토 우선순위 (11개)

| 순위 | 속성 | ChatGPT | Gemini | Claude | 사유 |
|---:|---|---|---|---|---|
| 1 | CO1 업무 소통 | I | D | P | 상충: Gemini D·ChatGPT I 대 Claude 긍정(P) |
| 2 | CO3 투명한 정보 공유 | I | P | I | 상충: ChatGPT·Claude I 대 Gemini 긍정(P) |
| 3 | PA2 업무 책임의식 | D | I | A | 검증 2모델(ChatGPT D·Gemini I) 선정, Claude 보류 |
| 4 | LA5 변화 관리 | D | I | A | 검증 2모델(ChatGPT D·Gemini I) 선정, Claude 보류 |
| 5 | CL1 운전 경험 | I | D | A | 검증 2모델(ChatGPT I·Gemini D) 선정, Claude 보류 |
| 6 | CL4 교육 훈련 | I | I | A | 검증 2모델(ChatGPT I·Gemini I) 선정, Claude 보류 |
| 7 | DM1 일관적 프로세스 | D | A | A | ChatGPT만 D, 나머지 보류 |
| 8 | PI1 문제 파악 | A | D | A | Gemini만 D, 나머지 보류 |
| 9 | LA7 지속적 진단 | I | A | A | ChatGPT만 I, 나머지 보류 |
| 10 | CL2 자체 진단 | I | A | N | ChatGPT만 I, Gemini 보류·Claude 미선정 |
| 11 | DM3 의사결정 책임 | I | N | N | ChatGPT만 I, 나머지 미선정(기준선도 미선정) |

순위 기준: ① 모델 간 해석이 상충하는 속성(한쪽이 긍정 근거 P) → ② 해시 검증된 두 모델이 모두 선정했으나 Claude만 보류한 속성(Claude 증거 수준 한계 가능) → ③ 1개 모델만 선정한 속성(D 우선).

## 4. 참고 사항

- 이번 ChatGPT 독립 결과는 기존 기준선(선정 10)과 비교해 기존 선정 10개를 모두 유지하고 9개(PA2, CO3, LA5, LA7, DM1, DM3, CL1, CL2, CL4)를 추가 선정했다(총 19). 추가분은 모두 위 전문가 검토 11개에 포함된다.
- 0/3 중 보류 포함 10개는 응답 완료 상태이나 자동 기각하지 않으며, 필요 시 전문가 일괄 확인한다.
- 이 비교는 역할 코드 대조이며 사실 원장·쪽 근거를 원본 PDF와 재대조하지 않았다. 역할이 같아도 근거가 다를 수 있다.
- ChatGPT 동결 4개 파일은 수정하지 않았다.
