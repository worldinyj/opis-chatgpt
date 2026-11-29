# C10-PRE-R5-E2E (Phase 2): 통합 시스템 데이터 구조 — 갭 분석 및 투표 어휘 호환성 검증

## 방법

사용자 지시에 따라 **신규 개발 전 기존 구현을 먼저 확인**했다. Phase 2~5의
각 항목을 기존 코드(`integration_platform/db`, `consensus`, `expert_review`,
`excel`, `dashboard`, `importer`, `contracts`)와 대조하여 "이미 구현·검증됨"
/ "갭 발견"으로 분류했다.

## Phase 2 항목별 갭 분석

| 항목 | 기존 구현 | 상태 |
|---|---|---|
| 데이터 모델 및 참조 무결성 검증 | `db/c02_sqlite.py` — event/standard/principle/attribute/review_key/source_revision/artifact/submission/ai_review/fact/fact_source/review_source/validation_run/validation_check/eligibility/snapshot/snapshot_slot/consensus/expert_review/audit_event 전 테이블에 FK·CHECK·UNIQUE 제약, 20개 셀프테스트(`selftest()`) | **이미 구현·검증됨, 재개발 없음** |
| 사건·속성·AI분석·근거·전문가판정 관계 | 동일 스키마: `review_key`(사건×속성) → `submission`(AI별) → `ai_review` → `fact`/`fact_source`/`review_source`(근거) → `expert_review`(전문가판정, `supersedes`로 이력) | **이미 구현됨** |
| 검증 계층별 상태 관리 | `validation_run`/`validation_check`(PASS/FAIL/HOLD/NOT_EXECUTED) + `eligibility`(ELIGIBLE/HOLD/REJECTED) + `snapshot_slot.availability`(MISSING/HOLD/ELIGIBLE/INCOMPLETE) — 계층이 이미 분리되어 있음 | **이미 구현됨** |
| 중복 방지 및 버전 관리 | UNIQUE 제약 다수, append-only 트리거(`*_update`/`*_delete` 차단), `snapshot.sealed` 봉인, `expert_review.revision`+`supersedes` | **이미 구현됨** |
| 원본 데이터 추적성 검증 | `artifact`(git_ref+path+blob+sha256), `source_revision`(expected/observed sha256·pages) | **스키마는 구현됨; 실데이터 연결은 미검증(아래 갭 참조)** |

**중복 개발 금지 원칙에 따라 위 5항목에 대한 재구현은 수행하지 않았다.**
전부 `SYNTHETIC-%` 전용(`CHECK(queue_id LIKE 'SYNTHETIC-%')`)이며
`actual_data_import`는 전역적으로 `false` — 실제 114건 데이터가 이 스키마에
삽입된 적이 없음을 재확인했다(의도된 안전장치이며 결함이 아님).

## 발견된 실제 갭: 투표 어휘 호환성

기존 `consensus/c04_consensus.py`는 **완전히 구현·검증된 3개 AI 교차판정
로직**이다(Phase 3의 핵심): `ROLE = {D,I,A,H,P,N} → {선정,판단보류,미선정}`,
`ALL_THREE_SELECTED → INTERNAL_CONSENSUS_SELECTED`, 그 외
`EXPERT_REVIEW_REQUIRED`, `MISSING`은 절대 미선정으로 취급하지 않음
(`test_zero_not_auto_reject`), 216개 역할조합×64개 가용성조합 전수 테스트.
**이 로직은 그대로 재사용하며 재개발하지 않는다.**

그러나 이 로직이 입력으로 받는 D/I/A/H/P/N 투표가 **실제 3개 AI의 원본
데이터와 호환되는지는 그동안 검증된 적이 없었다.** 전체 114건 원본
JSON(4,560개 속성 판정, 전수, 샘플 아님)을 pin된 Git blob으로 직접 재확인한
결과:

| 모델 | 실제 role 어휘 | c04_consensus 어휘와 관계 |
|---|---|---|
| GEMINI | `D`,`I`,`A`,`H`,`P`,`N` (role) + `선정`/`판단보류`/`미선정`(review_result) | **100% 네이티브 일치**(1,520건 중 예외 0건) |
| CLAUDE | 동일 | **100% 네이티브 일치**(동일 구조, 예외 0건) |
| CHATGPT | `DIRECT_REVIEW_CANDIDATE` / `INDIRECT_REVIEW_CANDIDATE` / `EDUCATION_ONLY` / `POSITIVE_LEARNING` / `ADDITIONAL_REVIEW_PENDING` / `INSUFFICIENT_OR_LOW_RELEVANCE_LEGACY` (6종, `standards/attribute_roles_v1.schema.json`) | **변환 레이어 없음 — 이번에 발견한 실제 갭** |

도구: `integration_platform/tools/r5_vote_vocabulary_compatibility_check.py`
(전체 4,560개 속성 판정 전수 실행, 5개 회귀 테스트). ChatGPT 1,520건,
GEMINI+CLAUDE 3,040건 전부 알려진 어휘 내에 있으며, GEMINI/CLAUDE는
불일치 0건으로 완전히 네이티브, ChatGPT는 6종 전부 매핑 테이블 범위
내(미매핑 범주 0건).

### 제안 매핑 (초안, 미확정)

`integration_platform/tools/r5_chatgpt_vote_translation_draft.py`에 제안
매핑을 문서화했다:

| ChatGPT role | 제안 letter | 근거 |
|---|---|---|
| DIRECT_REVIEW_CANDIDATE | D | 명칭 직접 대응 |
| INDIRECT_REVIEW_CANDIDATE | I | 명칭 직접 대응 |
| ADDITIONAL_REVIEW_PENDING | A | "pending"이 판단보류에 대응 |
| EDUCATION_ONLY | P | 미선정이나 긍정적 교육 신호로 추정 |
| POSITIVE_LEARNING | P | 명시적으로 긍정적 |
| INSUFFICIENT_OR_LOW_RELEVANCE_LEGACY | N | 근거 부족/무관련 |

**H(HOLD)는 어디에도 매핑하지 않았다** — ChatGPT 스키마에 "추가 정보
대기"에 해당하는 독립 필드가 없기 때문이다. 이 매핑은 `c04_consensus.py`,
`c02_sqlite.py`, 어떤 import/승인 경로에도 연결되지 않은 **독립 모듈**이며,
P/H/N 간의 구분이 `c04_consensus.py` 내부에서는 전부 "미선정"으로 동일하게
처리되므로 계산 결과에는 영향이 없지만, 하류 검토 패키지 분류에는 영향을 줄
수 있어 **전문가 확인 전까지 어디에도 적용하지 않는다.**

## Phase 3~5 항목 갭 분석 요약 (상세 실행은 전문가 확인 후)

| Phase | 항목 | 기존 구현 | 결론 |
|---|---|---|---|
| 3 | 3개 AI 교차판정 기준 확인 | `c04_consensus.py` RULE 1.0 | **완전 구현, 재개발 불필요** — 위 투표 어휘 갭만 해결 필요 |
| 3 | HOLD/근거부족 처리, 미확정-최종승인 분리 | `Slot.availability`(HOLD/MISSING/INCOMPLETE) + `approved/can_ship` 분리 필드 | **구현됨** |
| 4 | 전문가 검토 화면/패키지 | `expert_review/core_review.py`(권한·스냅샷·이력, 테스트 5개 통과) + `django_core_views.py`/`django_views.py`/templates(2개, 14~22줄 스켈레톤) | **백엔드 로직 구현·검증됨; Django 런타임 미실행**(패키지 미설치, 기존 블로커와 동일 원인) |
| 5 | Excel/CSV 내보내기 | `excel/c07_excel.py`, `c07_portable.py`(stdlib only, 17+2 테스트 통과) | **구현·검증됨** |
| 5 | 통합 DB 기반 통계/대시보드 | `dashboard/c08_dashboard.py`(7개 테스트 통과) | **구현됨(synthetic 범위)** |
| 5 | 테스트 DB 통합시험 | `db/c09_connection.py`, `c09_guard.py`, `c09_archive_audit.py` 등 | **synthetic 범위에서 구현·검증됨**; 실제 Django 런타임 연동 미실행 |

## 최종사용자 업무흐름 대응 현황

| 업무흐름 | 현재 상태 |
|---|---|
| 사건별 3개 AI 분석 결과 비교 | 교차판정 로직(Phase3) 구현됨; 투표 어휘 변환이 선행 필요(이번 발견) |
| 안전문화 40개 속성별 판정 비교 | `review_key`(사건×속성) 구조 존재; 실데이터 연결 전 단계 |
| 미진속성 일치/불일치 확인 | `consensus` 테이블의 `INTERNAL_CONSENSUS_SELECTED`/`EXPERT_REVIEW_REQUIRED` 상태로 설계됨 |
| 취약속성 선정 사유 비교 | `ai_review.rationale`/`counterevidence` 컬럼 존재; R5 트랙의 `fact_source`/`review_source`(section/printed_pages/pdf_pages)가 이미 이 컬럼과 1:1 대응 가능한 형태임을 확인(아래) |
| 원본 PDF 근거 확인 | R5 트랙(`r5_page_resolver`/`r5_pdf_consistency`)이 이미 실데이터 전수 검증 완료(E2B~E2D) |
| 전문가 검토 및 최종 판정 | `core_review.py` 백엔드 구현됨; UI 런타임 미검증 |
| Excel/CSV 내보내기 | 구현·검증됨 |
| 통합 DB 기반 통계·교육 활용 | 스키마/대시보드 구현됨; 실데이터 연동 전 단계 |

**참고**: `fact_source`/`review_source` 테이블 컬럼(`section`,
`printed_pages`, `pdf_pages`, `summary`)은 R5 트랙이 다뤄온 실제
`source_refs` 레코드의 필드(`section`, `printed_pages`, `pdf_pages`)와
이름까지 정확히 일치한다 — 스키마 설계 당시 이미 R5 트랙의 실데이터 구조를
고려했을 가능성이 높으며, 추가 매핑 설계 없이도 호환될 것으로 보인다(실제
삽입은 수행하지 않았으므로 "가능성"으로만 기록).

## 테스트

신규 14개(`test_r5_chatgpt_vote_translation_draft.py` 9 +
`test_r5_vote_vocabulary_compatibility_check.py` 5), 기존 83개 포함
**전체 97개 테스트** 실행(결과는 PROGRESS.json 및 실행 로그 참조).

## 전문가 검토 필요 목록

1. ChatGPT role→투표 letter 제안 매핑(특히 EDUCATION_ONLY/POSITIVE_LEARNING→P,
   INSUFFICIENT_OR_LOW_RELEVANCE_LEGACY→N) 확정 여부.
2. H(HOLD)를 ChatGPT 어느 범주에도 매핑하지 않은 것이 타당한지.
3. `fact_source`/`review_source` 스키마가 실제 R5 데이터 구조와 호환된다는
   관찰이 실제 임포트 설계로 이어져도 되는지(현재는 미연결 상태 유지).

## 제약사항 준수

기존 구현 재개발 없음(요구사항 1), 착수 전 갭 분석 선행(요구사항 2),
독립 분석 원본·R5-D/E1/E2B~E2D 산출물 무수정, 실제 DB 미반영, 매핑은
어떤 승인·import 경로에도 연결하지 않은 독립 모듈, approved/eligible/
can_ship/actual_data_import 전부 false 유지.
