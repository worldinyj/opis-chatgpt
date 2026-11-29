# Track C: 사용자 기능 완성 보고서 (C10-PRE-R5-E2H)

## 작업 정책 반영 확인

- ChatGPT 개별 검토 4개 분류(D/I/H/P)는 **기술적 잠정 기준**으로 채택해 화면에
  "표준화 판정"으로 표시한다. 전문가 최종 승인이 아님을 모든 화면에 명시.
- 레거시 잔여 1,223개 속성은 **UNDETERMINED**로만 표시하며 어디서도 A/N으로
  강제 변환하지 않는다(`r5_chatgpt_vote_translation_draft.translate_chatgpt_role`
  재사용, 신규 변환 로직 추가 없음).
- ChatGPT 독립 재분석을 이 세션이 대신 생성하지 않았다 — 화면은 **기존 실제
  데이터를 읽기만** 한다.

## 신규 모듈 (기존 Django 프로젝트 재사용, 신규 앱만 추가)

`integration_platform/review_ui/`: `data_sources.py`(읽기 전용 데이터
로더), `pdf_security.py`(경로 보안), `draft_store.py`(초안 전용 분리
SQLite), `views.py`/`urls.py`, `templates/review_ui/*.html`. 기존
`local_settings.py`/`local_urls.py`에는 템플릿 경로·URL 포함·신규 설정
2개(`OPIS_PDF_SOURCE_DIR`, `OPIS_REVIEW_DRAFT_DB_PATH`, 둘 다 기본값 없음 ·
미설정 시 기능 비활성화)만 추가했다. 기존 `fixture_role` 인증을 그대로
재사용(신규 인증 체계 없음). **c02_sqlite.py의 synthetic 승인 스키마는
전혀 건드리지 않았다** — 실제 사건 데이터는 그 스키마에 절대 들어가지
않는다.

## C-1. 사건 목록 및 대시보드 — `/review/events/`

실제 38개 사건을 R5 pinned manifest(E2B~E2D에서 이미 검증된 블롭)에서
직접 읽어 표시: 사건 발생일·발전소·호기·사건명(metadata.yaml),
ChatGPT 개별검토/잔여, Gemini·Claude 응답 수, PDF 확보 여부, 전문가 검토
진행(초안 저장소 연동). 발전소/연도/ChatGPT 검토상태로 검색·필터.
전체 집계 대시보드 섹션 포함.

## C-2. 40속성 통합 검토 화면 — `/review/events/<사건>/`

`standards/safety_culture_40.json`에서 10원칙·40속성 전체를 읽어 매 속성마다
3개 AI의 **원 판정(raw_role)**과 **표준화 판정**(ChatGPT만 해당, 미확정이면
UNDETERMINED 명시), 결과(선정/미선정/판단보류), 판단 사유, 일치/불일치/
입력미완료 배지를 표시한다. "입력미완료"는 ChatGPT가 아직 개별 검토하지
않은 경우에만 표시되며 불일치와 구분된다.

## C-3. 원본 PDF 근거 뷰어

- `pdf_security.resolve_pdf_path()`: **요청에서 파일명을 절대 받지 않는다**
  — 서버가 사건의 38개 화이트리스트 queue_id만 허용하고 내부적으로
  event_id→`<base>/<event_id>.pdf`로만 매핑, `relative_to(base)` 확인으로
  경로 조작·심링크 탈출을 차단(경계조건 9개 테스트로 고정).
- 물리 페이지/인쇄 페이지 구분: R5의 `r5_page_resolver`(이미 검증된 코드,
  재개발 없음)를 그대로 재사용해 각 근거의 인쇄 페이지를 물리 페이지로
  해석하고, 근거 링크는 `#page=N`으로 해당 페이지에 바로 이동한다.
- 해석이 모호/미확정(`ALL_UNIQUE_CANDIDATES` 아님)인 근거는 "⚠검증필요"
  경고를 표시한다(자동 오류 확정 아님, E2D의 구조/의미 분리 원칙 유지).
- 원본 SHA-256 불일치는 **경고 후 명시적 확인(`?ack=1`) 전까지 서비스하지
  않음**(409). 미확보/미구성 상태는 각각 별도 안내 화면.
- **이 샌드박스 환경에는 실제 PDF가 하나도 없다**(`.gitignore`로 커밋
  금지, 로컬 전용) — 합성 더미 PDF로만 경계조건을 검증했다. 전문가가
  로컬에서 실제 PDF로 재현하는 방법은 아래 6번에 안내.

## C-4. 전문가 검토 및 결과 내보내기

- 3-AI 비교·사유는 C-2 화면에 통합.
- 검토 초안 저장: `draft_store.py`(c02_sqlite.py와 완전히 분리된 단순
  append-only SQLite, `approved` 컬럼은 `CHECK(approved=0)`으로 **삽입
  자체가 항상 거부**됨 — 코드 변경으로도 몰래 승인 전환 불가능하게
  설계). revision 자동 증가, EXPERT만 작성 가능(QA/READER는 폼 자체가
  보이지 않고 POST도 403).
- Excel/CSV 내보내기: 사건별 40속성 비교표 CSV는 신규(실제 사건 비교
  데이터용 export가 기존에 없었음 — stdlib `csv`만 사용, 신규 의존성
  없음). 합성 데이터 기반 Excel(c07) 및 대시보드(c08)는 **재개발하지
  않고 기존 모듈을 그대로 사용**(Track C-2에서 이미 실행 검증됨).

## 실제 테스트 결과 (커밋 전 단독 실행)

| 파일 | 테스트 수 | 결과 |
|---|---|---|
| `test_pdf_security.py` | 9 | PASS |
| `test_draft_store.py` | 9 | PASS |
| `test_review_ui.py`(Django Client, 실제 HTTP) | 19 | PASS |
| **합계** | **37** | **37 PASS** |

로그: `integration_platform/acceptance/c10_pre_r5/trackc_review_ui/PRECOMMIT_TEST_LOGS.txt`.
`run_local_suite.py`의 `SUITES`에 3개 항목(`REVIEW-UI-PDF-SEC`,
`REVIEW-UI-DRAFT`, `REVIEW-UI-WEB`)을 추가했다 — 이 커밋이 반영된 뒤
전체 공식 회귀(preflight가 HEAD 기준 blob을 요구하므로 커밋 후 실행 필요)
결과는 후속 보고서에서 확인한다.

## 실제 수동 HTTP 검증 (대체 포트 8899, Track C-2와 동일한 환경 제약)

로그인 → 사건목록(발전소=월성 필터 11건 확인) → 사건상세(ROOT-001, 40속성
렌더링, PDF 근거링크·경고 확인) → PDF 미구성(404) → 합성 PDF 구성 후
해시불일치 경고(409) → `?ack=1` 열람(200) → 알 수 없는 사건(404) →
경로조작 시도(404) → CSV 내보내기(정상) 전부 확인.

## 접속 방법 (Track C-2와 동일 서버, 신규 화면만 경로 추가)

```bash
.venv/bin/python integration_platform/local/local_web.py run --workspace "$HOME/opis-web-001"
```

브라우저: `http://127.0.0.1:8000/` (로그인 후 `/review/events/`로 자동 이동).
실제 PDF 열람을 테스트하려면 서버 실행 전:
```bash
export OPIS_PDF_SOURCE_DIR="/path/to/local/pdfs"   # <event_id>.pdf 파일들, 예: 250112W2.pdf
```
초안 저장은 워크스페이스가 준비되어 있으면(`local_web.py init` 완료) 자동으로
`<workspace>/review_drafts.sqlite`에 저장되며 별도 설정이 필요 없다.
GUI 확인이 필요한 항목: 모든 화면의 레이아웃/표 가독성(이 환경은 CLI만
가능하므로 HTTP 응답 본문으로만 확인했다).

## 재개발하지 않은 항목 (명시)

3-AI 교차판정 핵심 규칙(c04_consensus.py), 합성 승인 DB 스키마
(c02_sqlite.py), 인증(fixture_role), Excel(c07), 대시보드(c08), 페이지
해석 로직(r5_page_resolver) — 전부 기존 그대로 재사용.

## 제약사항 준수

독립 분석 원본 무수정(읽기 전용), Track A/B 미접촉, main 미접촉, 운영 DB
미반영(draft_store는 approved=0 강제, c02 스키마와 완전 분리), 전문가 최종
판정 임의 확정 없음(ChatGPT 매핑은 "기술적 잠정 기준"으로만 표시),
approved/eligible/can_ship/actual_data_import 전부 false,
비밀키·비밀번호·venv·로컬 DB·비공개 PDF 전부 미커밋.
