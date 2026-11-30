# Track D 다음 실행 게이트 — 상태 정정 및 진행 지침

작성일: 2026-11-30
기준 브랜치: `develop/integration-platform`
기준 상태: `integration_platform/PROGRESS.json` (Track D E2I)

## 1. 공식 저장소 상태

- Track D D-1~D-7 관리·검증 도구는 구현 완료.
- 공식 보고서: `integration_platform/docs/C10_PRE_R5_E2I_TRACKD_INDEPENDENT_ANALYSIS_SUPPORT_REPORT.md`
- D-1 인벤토리: 38개 사건의 SHA-256·페이지 수 등록정보 38/38 존재.
- D-2 로컬 원본 PDF 식별 도구: 실제 PDF가 없는 개발 환경에서는 합성 PDF만으로 경계 테스트.
- D-3 중립 입력 패키지 생성 도구: 기존 ChatGPT/Gemini/Claude 판정, report.md, fact/learning ledger 등을 배제.
- D-4 ChatGPT 적용 프롬프트: 공통 프롬프트 본문을 수정하지 않고 ANALYZER=CHATGPT 및 출력 경로만 지정.
- D-5 스키마 검증, D-6 진행관리, D-7 버전 경로 보호 완료.
- Track D 신규 독립 재분석: 38/38 NOT_STARTED.
- E2I 공식 회귀: 29 suites PASS, 2 dependency-blocked suites, 0 FAIL, 308 individual tests (PROGRESS 기록).

## 2. 이전 보조 기록의 해석상 주의

`DRIVE_ORIGINAL_PDF_ACQUISITION_PREFLIGHT_20261130.json`의 Drive fetch 응답 및 파일 크기 정보, `DRIVE_ORIGINAL_PDF_PAGE_COUNT_RECHECK_20261130.json`의 PDF 페이지 수 관찰은 **로컬 원본 바이너리의 SHA-256 전수검증 완료를 의미하지 않는다**.

특히 페이지 수가 등록값과 일치하더라도 동일 판본임을 보장하지 않는다. 기존 보조 기록을 근거로 38건의 SHA-256 검증 완료, 원본 바이너리의 맥북 로컬 확보 완료 또는 독립 분석 착수를 주장하지 않는다.

이번 실행 게이트의 정확한 상태:
- 등록 SHA-256/페이지 수 메타데이터: 38/38 존재
- 로컬 원본 PDF SHA-256 + 페이지 수 재검증: 아직 미완료
- 독립 분석 입력 패키지: 아직 생성·검증 전
- ChatGPT 신규 독립 재분석: 0/38
- 승인/실제 DB 반영: 금지 및 미실행

## 3. 다음 실행 순서 (맥북 로컬 체크아웃)

저장소 루트에서 실행:

```bash
python3 -m pip install -r integration_platform/requirements-local.txt
python3 integration_platform/trackd/pdf_inventory.py --format csv
```

각 사건의 실제 원본 PDF 경로를 확보한 뒤, 반드시 D-2를 실행한다:

```bash
python3 integration_platform/trackd/pdf_identity_check.py ROOT-001 "/absolute/path/to/original.pdf"
```

ROOT-001에서 `overall: VERIFIED`, `sha256_status: MATCH`, `page_count_status: MATCH`가 확인되면 나머지 37건에도 같은 검사를 수행한다. 하나라도 `NOT_VERIFIED`이면 해당 사건 분석을 시작하지 않는다. PDF 파일은 저장소에 추가하거나 커밋하지 않는다.

검증을 통과한 사건에 대해서만 중립 입력 패키지를 생성한다:

```bash
python3 integration_platform/trackd/independent_input_package.py ROOT-001 > /tmp/ROOT-001-independent-input.json
python3 integration_platform/trackd/schema_compatibility_check.py --help
python3 integration_platform/trackd/versioning_check.py chatgpt/cases/2025/250112W2/v1/review.json --queue-id ROOT-001
```

위 마지막 두 명령은 도구 사용법/출력 경로 확인용이다. 실제 분석 결과를 만들거나 저장하지 않는다.

## 4. 독립 재분석 보호 조건

- 공통 프롬프트 `prompts/independent_ai_review_v1.0.md` 원문 그대로 적용.
- ChatGPT 분석 중 기존 `cases/`, Gemini/Claude 산출물, 통합 엑셀, 기존 후보 목록, fact/learning ledger를 열람하지 않는다.
- 출력은 `chatgpt/cases/<year>/<event_id>/v<N>/`만 사용하고 기존 결과를 덮어쓰지 않는다.
- 최초 파일 생성 전에 해당 사건의 PDF identity가 VERIFIED인지 확인한다.
- review.json은 D-5 스키마 검증을 거친 후에만 신규 버전으로 등록한다.
- 분석 결과 생성은 독립 세션에서 수행하며, 이번 준비 단계에서 판정·속성·근거를 추정하지 않는다.
- `approved`, `eligible`, `can_ship`, `actual_data_import`, `main_merge`는 모두 false 유지.

## 5. 완료 판정

다음 조건이 모두 충족되어야 ROOT-001 시범 독립 재분석을 시작할 수 있다:
1. 원본 PDF 실제 파일을 맥북에서 열 수 있음.
2. D-2 결과가 VERIFIED.
3. D-3 중립 입력 패키지에서 기존 분석·타 모델 결과가 배제됨.
4. D-7이 신규 버전 경로를 허용함.
5. 공통 프롬프트와 CHATGPT 적용 지침이 함께 준비됨.

이 문서는 실행 지침 및 상태 해석 정정이며, 실제 PDF 검증이나 독립 분석이 실행되었다는 기록이 아니다.
