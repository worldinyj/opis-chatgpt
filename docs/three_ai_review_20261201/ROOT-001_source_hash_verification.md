# ROOT-001 원본 PDF 해시 검증 기록

- 검증일: 2026-12-01
- 대상: Google Drive 사본 `2025-01-12_월성2호기 액체폐기물계통 밸브 오배열에 의한 비계획적인 방사성물질 방출.pdf` (Drive ID 1cDeFRY-I_CtPQuKxiOdVEIG1mUjIz6OC)
- 계산 SHA-256: `9a8fa2e68c80b7e7d6faa86e9988e2121fe2b673e7a24398bedbc0523fb007f4`
- 기준값(큐·ChatGPT·Gemini): 동일 → **일치**
- 크기 1,765,325 bytes, 물리 35쪽 (인쇄쪽 1~31 + 표지·요약 4쪽)

## 의미와 한계
- Claude가 입력으로 쓴 "Drive 텍스트 추출본"의 원본이 큐 기준 PDF와 동일한 바이너리임을 확인했다. (Claude 자신이 해시를 계산한 것은 아님 — 사후 확인)
- Claude 인쇄쪽 인용은 앞선 대조에서 이 PDF 쪽 구성과 일치했다.
- 남은 항목: ① Claude `review.json`의 `source.sha256`/`pdf_page_count`는 여전히 null (원본 보존, 수정 안 함) → INTAKE에 사후 검증 기록 필요, ② Claude의 타 사건(ROOT-038) 전사문 1건 노출 고지는 해소되지 않음, ③ Gemini INTAKE `eligible=false` 사유(통합 대기) 별도 처리.
- 저장소는 읽기 전용이라 INTAKE_STATUS는 갱신하지 못했다.
