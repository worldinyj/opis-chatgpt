# Track C-2: Django 실제 실행 환경 구축 보고서 (C10-PRE-R5-E2G)

## 1. 기존 구조 확인 (재개발 금지 원칙)

`integration_platform/local/`에 이미 완전한 로컬 실행 체계가 준비되어 있었다
(`docs/C09_F4_LOCAL_RUNTIME_GUIDE.md`에 기록된 과거 작업): `local_settings.py`,
`local_urls.py`, `local_web.py`, `requirements-local.txt`,
`run_local_suite.py`, `test_local_runner.py`, `test_django_core.py`,
`templates/registration/login.html`. 이전 세션들은 "Django import spec
없음"(미설치)으로 **실제 실행을 한 번도 완료하지 못했다**. 이번 Track C-2는
**이 기존 구조를 그대로 재사용**하여 처음으로 실제 실행했다 — 신규 Django
프로젝트나 뷰를 만들지 않았다.

## 2~4. 격리된 가상환경/의존성/DB

- 가상환경: 저장소 루트 `.venv/`(`.gitignore`에 이미 `.venv/` 패턴 존재,
  커밋되지 않음 확인).
- 설치: `.venv/bin/python -m pip install -r integration_platform/local/requirements-local.txt`
  → Django 5.2.19, jsonschema 4.26.0, scikit-learn, statsmodels 등 설치 성공.
- DB/워크스페이스: `local_web.py init --workspace <repo 외부 경로>`가 요구하는
  대로 **저장소 바깥**(이번에는 세션 스크래치 디렉터리)에만 SQLite/비밀키를
  생성했다. 비밀번호는 12자 이상 대화형 입력, `secret.txt`는 0600 권한.
  **워크스페이스, DB, 비밀키는 Git에 커밋하지 않았다**(제약사항 준수,
  `git status --ignored`로 재확인).

## 5. Django check / migration / 기존 테스트 실제 실행

명령: `.venv/bin/python integration_platform/local/run_local_suite.py --report-dir <경로>`

| 결과 | 스위트 수 |
|---|---|
| PASS | 20 |
| BLOCKED_DEPENDENCY | 2 (`C07`, `C07-ROUNDTRIP` — `artifact_tool` 미설치, 기존에 알려진 환경 제약, 신규 아님) |
| FAIL | 0 (아래 버그 수정 후) |

**실제 통과한 개별 시험 231개**(PASS 스위트 합계). `C06-WEB`(Django 전용,
6개)이 **처음으로 실제 실행되어 전부 통과**했다: `test_csrf`,
`test_disabled`, `test_expert_revision`, `test_login_required`,
`test_pending`, `test_qa_read_only`. 로그에 `System check identified no
issues (0 silenced)` — **Django check 통과**, migration 14건 전부 `OK`.
전체 로그: `integration_platform/acceptance/c10_pre_r5/trackc2_django_execution/`.

### 발견 및 수정한 실제 버그

최초 실행 시 `C02 FAIL` (`expected_tests: 61` vs `observed_tests: 10779`).
원인: `run_local_suite.py`의 C02 전용 정규식 `^PASS (\d+) `가 "PASS 38
events", "PASS 1520 review keys", "PASS 4560 explicit slots" 같은 **데이터
건수 출력 줄**까지 전부 "시험 통과 수"로 잘못 합산(20+38+40+1520+4560+19+22+4560
=10779)했다. 실제 "PASS 20 checks; SQLite...", "PASS 19 R1 tests;
SQLite...", "PASS 22 R2 checks; SQLite..." 세 줄의 합(20+19+22=**61**)만이
진짜 시험 통과 수다. 정규식을
`^PASS (\d+) (?:\w+ )?(?:checks|tests?)\b.*SQLite`로 수정해 재실행한 결과
정확히 61로 일치, `C02 PASS`. **독립 분석 원본이 아닌 이 저장소 자체의 로컬
실행기 코드**이므로 수정했다(요구사항 9).

## 6~7. 로컬 서버 실행과 화면별 검증

포트 8000이 이 머신의 **무관한 기존 프로세스**(제가 시작한 것이 아님)에
점유되어 있어, `local_web.py`를 그대로 두고 동일한 초기화 로직을 재사용하는
대체 포트(8899) 실행 스크립트로 검증했다(코드 재개발이 아니라 포트 번호만
다르게 기동).

실제 HTTP 요청으로 검증(전체 트랜스크립트:
`MANUAL_HTTP_VERIFICATION_TRANSCRIPT.txt`):

| 화면/기능 | 검증 방법 | 결과 |
|---|---|---|
| 로그인 | GET/POST `/accounts/login/` | 200 폼 렌더링, CSRF 토큰, 로그인 성공 302 |
| 미인증 접근 차단 | GET 검토화면(쿠키 없음) | 302 로그인으로 리다이렉트 |
| 사건별 3개 AI 비교 | GET `/fixture/core-review/SYNTHETIC-001-PA1/` | CHATGPT/GEMINI/CLAUDE 역할·판정 비교 표 렌더링 |
| 검증 계층별 상태 표시 | 동일 화면의 "입력 상태" 열 | ELIGIBLE/HOLD 구분 렌더링 확인(SYNTHETIC-002-WP1에서 HOLD 확인) |
| 미확정-승인 상태 구분 | SYNTHETIC-002-WP1(PENDING_INPUT) | "읽기 전용 또는 입력 대기"만 표시, 편집 폼 미노출 — 올바른 동작 |
| 전문가 검토 및 판정 이력 | POST 초안 제출 후 재조회 | 결정/사유/작성자/시각 표시, revision 0→1 증가 확인 |
| 안전문화 40개 속성 비교 | 복수 코드(PA1, WP1) 접근 | 동작하나 한 화면에 1개 속성만 표시(아래 미해결 항목) |
| 취약속성 선정 사유, 원본 PDF 근거 확인 | 화면 자체 문구 확인 | **화면이 스스로 "후속 연결 대상"이라고 명시** — 기존에 알려진 미연결 상태, 이번에 새로 발견한 결함 아님 |
| Excel/CSV 내보내기 | 별도 CLI(`c07_portable.py`, 웹 화면 아님) | 기존 17개 테스트로 이미 검증됨(C07-PORTABLE PASS); 재개발 없음 |
| 대시보드/통계 | `c08_dashboard.py <output.html>` 직접 실행 | 17KB 합성 대시보드 HTML 실제 생성 확인(스크래치 디렉터리, 미커밋) |

### 미해결/미연결 항목 (신규 개발 범위 확대 금지에 따라 이번에 구현하지 않음)

1. 근거 참조·원문 PDF 확인 화면 미연결(화면 자체가 "후속 연결 대상"이라고
   표시) — R5 트랙의 `fact_source`/`review_source` 실데이터 연결이 필요하며,
   Phase 2(E2E)에서 이미 "가능성 관찰"로만 기록하고 실제 연결은 보류함.
2. 한 화면에 40개 속성 전체를 한눈에 비교하는 뷰는 없음(속성별 개별 URL만
   존재) — 신규 UI 개발이 필요한 영역이나 이번 작업 범위에서 확대하지 않음.
3. 포트 8000 충돌은 이 머신의 환경 문제(무관한 기존 프로세스)이며 코드
   결함이 아님.

## 8. 재개발하지 않은 항목

Django 프로젝트 구조, 인증, 합의 로직, DB 스키마, Excel/대시보드 — 전부
기존 구현을 그대로 사용했다. 유일한 코드 변경은 (5)의 정규식 버그 수정
한 줄이다.

## 9. 실제 사용 중 발견한 오류 수정

위 C02 정규식 버그 수정 완료(재실행으로 확인, FAIL→PASS).

## 10. 실행 명령/접속 방법 안내 (전문가 직접 재현용)

```bash
# 1. 격리된 가상환경 (저장소 루트에서)
python3 -m venv .venv
.venv/bin/python -m pip install -r integration_platform/local/requirements-local.txt

# 2. 전체 로컬 시험
.venv/bin/python integration_platform/local/run_local_suite.py --report-dir "$HOME/opis-tests-$(date +%s)"

# 3. 합성 웹 데모 초기화 (저장소 바깥 경로 필수, 매번 새 디렉터리)
.venv/bin/python integration_platform/local/local_web.py init --workspace "$HOME/opis-web-001"
#  -> fixture:expert 비밀번호를 직접 입력(12자 이상, 기억해 둘 것)

# 4. 서버 실행 (기본 포트 8000; 사용 중이면 아래처럼 환경변수로 대체 로직 필요)
.venv/bin/python integration_platform/local/local_web.py run --workspace "$HOME/opis-web-001"
```

- 접속 URL: `http://127.0.0.1:8000/` (로그인 후 `SYNTHETIC-001-PA1` 검토화면으로 자동 이동)
- 테스트 계정: `fixture:expert` / 2단계에서 직접 설정한 비밀번호(이 보고서에는
  비밀번호를 기록하지 않음 — 매 초기화마다 새로 설정)
- 종료: Ctrl+C. `워크스페이스/시크릿/DB는 Git에 올리지 말 것`(제약사항).

## 11. 화면 캡처

이 실행 환경은 GUI 브라우저가 없는 CLI 세션이라 **이미지 스크린샷을 생성할
수 없었다**. 대신 `MANUAL_HTTP_VERIFICATION_TRANSCRIPT.txt`에 실제 HTTP
요청/응답 전문(렌더링된 HTML 본문 포함)을 저장해 화면 내용을 텍스트로
완전히 재현 가능하게 했다. 전문가가 직접 브라우저로 접속하면 위 10번 안내로
동일 화면을 볼 수 있다.

## 테스트/산출물

- `integration_platform/local/run_local_suite.py` (1줄 버그 수정)
- `integration_platform/acceptance/c10_pre_r5/trackc2_django_execution/LOCAL_SUITE_REPORT_RUN2.json`
- `integration_platform/acceptance/c10_pre_r5/trackc2_django_execution/C06_WEB_DJANGO_TEST_LOG.txt`
- `integration_platform/acceptance/c10_pre_r5/trackc2_django_execution/MANUAL_HTTP_VERIFICATION_TRANSCRIPT.txt`

## 제약사항 준수

독립 분석 원본 무수정, Track A/B 미접촉, main 미접촉, 운영 DB 미반영,
전문가 매핑 정책(Track C-1)과 무관, approved/eligible/can_ship/
actual_data_import 전부 false 유지, 가상환경(`.venv/`)·비밀번호·비밀키·
로컬 테스트 DB(워크스페이스 전체) 전부 저장소 바깥에 생성하고 커밋하지
않음(`git status --ignored`로 확인).
