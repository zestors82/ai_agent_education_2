# ROADMAP — bakerydemo 현대화(Wagtail 8.1 · Django 6 · Python 3.12)

이 문서는 수정 워크플로우를 단계로 쪼갠 로드맵이다. 이 문서를 쓰는 지금 **올리기 자체는 이미 한 커밋으로 끝났다**(`10a3385`, 태그 `upgraded`). 그래서 이 로드맵은 (1) 올리기를 단계로 나눈 틀과 (2) 각 단계를 하네스(ID · 매핑 · 영향 범위 선별 · 리뷰)로 **단계별로 검증하는 순서**를 겸한다. 단계의 실제 작업은 이 문서에서 하지 않는다.

## 0. 먼저 알아 둘 것

- **우선 읽는 규칙:** CLAUDE.md(공통 규칙 · ID 컨벤션 · 테스트 표준 · 매핑 유지 · 영향 범위 선별) · `docs/FEATURE_CHECKLIST.md`(기능 ID 46개) · `docs/TEST_STANDARD.md` · `docs/FEATURE_MAP.md` · `harness/CONTRACT.md`.
- **최상위 목적(두괄식):** 유저가 쓰는 기능과 외부 연동 API를 그대로 둔 채 Wagtail 8.1 · Django 6 · Python 3.12로 올린다.
- **정량 완료 조건:** ① `pip show` → Wagtail 8.1.x · Django 6.x, `python --version` 3.12, `pip check` 충돌 0 ② 기능 46개 모두 매핑 행 · 테스트 있음(`select_tests.py --check` 빠짐 0, `test_ids.py` 통과) ③ `manage.py test` 전체 통과(테스트 수가 기준점보다 줄지 않음) ④ 원본(`.venv`)에서도 같은 테스트 통과 ⑤ 데이터 페이지 31 · 이미지 37 · 문의 1 그대로 ⑥ `manage.py check` 오류 0 · `makemigrations --check` 변경 없음 ⑦ 올린 결과 커밋 · 태그, 남은 변경 없음.
- **정성 완료 조건:** 화면(글 · 순서 · 링크)이 원본과 같고, 달라진 줄은 모두 `notes/decisions.md`에 까닭과 함께 사람이 정했다. ☰ 메뉴는 브라우저로 직접 열린다.
- **문서가 권한 것과의 차이(추측):** 공식 업그레이드 문서는 「기능 릴리스 하나씩」을 권한다(`docs/RESEARCH_DOCS_MCP.md` ⑥). 이 프로젝트는 한 번에 올렸고 그 대가가 `notes/decisions.md` 7 · 8번(권한 이름 충돌 · 검색어 통계 소실)이다. 아래 단계는 한 번에 올린 결과를 단계로 나눠 검증하는 틀이다.
- **현재 상태:** 단계 1~4의 변경은 모두 `10a3385`에 들어 있다. 단계별 영향 범위 선별 · 단계별 리뷰 기록은 아직 없다(`docs/REVIEW_LOG.md`가 비어 있음). 단계 5의 브라우저 확인은 한 번 했다(`notes/report.md`).

## 1. 단계 한눈에

| 단계 | 이름 | 해결 대상(`notes/problems.md`) | 변경 범위 | 위험 | 상태 |
|---|---|---|---|---|---|
| 1 | 의존성 판과 새 가상환경 | 문제 1(P1~P7) | `requirements/base.txt`, `.venv312`(저장소 밖) | 낮음 | 변경 완료 · 단계별 검증 필요 |
| 2 | 코드 · 설정 이관 | 문제 2 · 4(C1~C6) | `bakerydemo/**/*.py`(models · views · settings · urls · hooks), `templates/includes/head.html`, `static/wagtailfontawesome/` | 중간 | 변경 완료 · 단계별 검증 필요 |
| 3 | 마이그레이션 · 예제 데이터 | 문제 3(C3 · D1) | `bakerydemo/*/migrations/*`, `base/fixtures/bakerydemo.json` | 높음 | 변경 완료 · 단계별 검증 필요 |
| 4 | 실제 DB 올리기와 데이터 보존 | 데이터(D1~D3) | `bakerydemodb`(조건부: 백업 후) | 높음 | 완료(권한 충돌 · 검색어 통계 소실 사람이 받음) |
| 5 | 프런트 확인 · 최종 회귀 | 문제 5(F1~F5) · 전체 | 변경 없음(확인) | 낮음 | 일부(☰ 확인함) · 전체 회귀 반복 필요 |

의존 순서: 1 → 2 → 3 → 4 → 5. 각 단계는 앞 단계의 완료 조건이 참일 때만 시작한다. 단계마다 변경 범위 밖은 읽기만 한다.

## 2. 단계별 설계

### 단계 1 — 의존성 판과 새 가상환경

- **작업 목적:** 목표 판을 설치할 수 있는 환경을 만든다(Python 3.12 · Django 6 · Wagtail 8.1).
- **선행 조건:** 기준점 태그 `baseline-tests2`(이 문서의 9단계에서 새로 정한다) 또는 `harness-v1`. 원본 `.venv` · `legacy-start`는 건드리지 않는다.
- **해결 대상:** P1(Django 4.0 묶음) · P2(Wagtail 2.16 · Python 3.10) · P3(wagtailfontawesome) · P4(debug-toolbar) · P5(2022 설치 목록 38개) · P6(Pillow Python 3.12) · P7(setuptools 81).
- **변경 범위:** 고침 — `requirements/base.txt`. 고치지 않음 — `requirements/production.txt`, `.venv/`, `setup/`.
- **작업 방법:** ① 키트 Python 3.12로 `.venv312` 만들기 ② `pip install`(Wagtail 8.1 · Django 6 · wagtail-modeladmin 2.5 · debug-toolbar 9 · dotenv) ③ `pip check` ④ `base.txt`를 설치된 판 범위로 갱신. 참조: `docs/RESEARCH_DOCS_MCP.md` ⑥(공식 지원 표 · 8.1/8.0 노트).
- **예상 결과:** 설치 성공, 충돌 0. 앱은 아직 뜨지 않는다(단계 2 전).
- **완료 조건:** `pip show wagtail django` → 8.1.x · 6.x · `.venv312` Python 3.12.x · `pip check` 충돌 0.
- **참조 기능 · 코드 · 테스트:** 모든 기능의 전제. 영향 범위 선별: `requirements/*`는 공용 코드라 전체 테스트(단계 2에서 첫 실행).
- **실행 방법:** 아래 「검증 명령」.

### 단계 2 — 코드 · 설정 이관

- **작업 목적:** 새 판에서 앱이 로딩되고(`check` 통과) 화면이 원본과 같게 나온다.
- **선행 조건:** 단계 1 완료.
- **해결 대상:** C1(`wagtail.core.*` → `wagtail.*`) · C2(`edit_handlers` → `panels`, `StreamFieldPanel` 등 통합) · C4(`modeladmin` → `wagtail_modeladmin`) · C5(검색 `Query` 위치) · C6(`INSTALLED_APPS`) · P3(FontAwesome 정적 파일화).
- **변경 범위:** 고침 — `bakerydemo/base|blog|breads|locations|search/*.py`, `bakerydemo/settings/base.py`, `bakerydemo/urls.py`, `base/wagtail_hooks.py`, `templates/includes/head.html`, `static/wagtailfontawesome/`. 고치지 않음 — `tests/`, `tests/expected/`, `bakerydemo/templates/` 중 화면 구조.
- **작업 방법:** import 경로와 패널 이름을 치환하고 설정의 앱 이름을 바꾼다. 화면 문구와 구조는 바꾸지 않는다(제약).
- **예상 결과:** `manage.py check` 통과. 마이그레이션 · fixture 때문에 아직 테스트 DB 로딩은 실패한다(단계 3 전).
- **완료 조건:** `manage.py check` 오류 0, 옛 경로(`wagtail.core`) 0건(`grep`), 앱 코드에서 지원 중단 경고 0(`-Wa`).
- **참조 기능 · 코드 · 테스트:** 기능 NAV · PAGE · BLOG · BREAD · LOCATION · SEARCH · CONTACT(모델 · 뷰 · 템플릿). 영향 범위 선별: `settings/*` · `urls.py`가 공용이라 전체.
- **검증:** 단계 3과 함께 테스트.

### 단계 3 — 마이그레이션 · 예제 데이터

- **작업 목적:** 새 판의 DB 구조를 만들고(마이그레이션), 예제 데이터가 새 구조로 올라가게 한다.
- **선행 조건:** 단계 2 완료.
- **해결 대상:** C3(StreamField JSON 저장) · D1(마이그레이션 일괄) · fixture 이름 · `locale` · 권한 구조.
- **변경 범위:** 고침 — 새 마이그레이션(`base 0007` · `blog 0004`), 옛 마이그레이션의 import 경로, `base/fixtures/bakerydemo.json`(이름 · `permission` · `locale`). 고치지 않음 — 본문 데이터 내용.
- **작업 방법:** `makemigrations`로 새 마이그레이션을 만들고, fixture의 모델 이름을 새 스키마에 맞춘다(내용 불변). 테스트 DB에서 로딩이 되는지 본다.
- **예상 결과:** `makemigrations --check` 변경 없음, 테스트 DB에 31 · 37 · 1이 올라간다.
- **완료 조건:** `makemigrations --check` 변경 없음 + 기능 테스트 전체 통과(검색의 Bagel 한 줄은 사람이 받은 달라진 점, `decisions.md` 6번).
- **참조 기능 · 코드 · 테스트:** F-DATA-001~005(T-DATA-…), F-CONTACT-003, F-PAGE-003 · F-BLOG-005 · F-LOCATION-004(본문). 영향 범위 선별: `*/migrations/*` · `fixtures/*`는 공용이라 전체.
- **테스트 실패 시:** 원인을 추적해 코드에서 고친다. 테스트 · 기대값을 임의로 바꾸지 않는다. 새 판의 동작이 원본과 달라진 줄은 멈추고 사람에게 묻는다.

### 단계 4 — 실제 DB 올리기와 데이터 보존

- **작업 목적:** `bakerydemodb`를 새 판으로 올리고 데이터를 지킨다.
- **선행 조건:** 단계 3 완료 + 테스트 전체 통과 + 서버 꺼짐 + DB를 저장소 밖에 복사해 둠(`..\bakerydemodb.before`).
- **해결 대상:** D1 · D2(검색 색인) · D3(데이터 수) · 지워지는 데이터(검색어 통계).
- **변경 범위:** 고침 — `bakerydemodb`. 고치지 않음 — `.venv`, 앱 코드.
- **작업 방법:** `migrate` → 막히면 원인 보고 → `update_index` → 전후 수 비교. 사라지는 데이터가 있으면 빼 두었다가 되돌린다.
- **예상 결과:** 페이지 31 · 이미지 37 · 문의 1 그대로. 권한 이름 충돌 · 검색어 통계 소실은 알려진 일(`decisions.md` 7 · 8번).
- **완료 조건:** 전후 수 같음 + `check` 오류 0 + 새 서버가 실제 DB로 화면 · API 응답.
- **참조 기능 · 코드 · 테스트:** F-DATA-001~005, F-API-001~006. 영향 범위: 실제 DB는 테스트로 직접 확인할 수 없어 `notes/report.md`의 전후 표와 `real_db_check`로 본다.

### 단계 5 — 프런트 확인 · 최종 회귀

- **작업 목적:** 지원 끝난 JS(jQuery 1.12 · Bootstrap 3)가 새 판에서도 동작하는지 보고, 전체 기능 보존과 최초 문제 해결을 종합 확인한다.
- **선행 조건:** 단계 4 완료.
- **해결 대상:** F1~F5(☰ 메뉴 · 드롭다운 · FontAwesome) · 최초 문제 1~6 전체.
- **변경 범위:** 변경 없음(확인). 프런트 교체(보안 이유)는 사람이 정하면 별도 단계.
- **작업 방법:** 새 서버(8041)를 켜 375px 폭에서 ☰를 눌러 본다 · 푸터 아이콘 글꼴 확인 · 전체 회귀 · 완료 조건 표 채우기.
- **완료 조건:** 위 「정량 · 정성 완료 조건」 전부.
- **참조 기능:** F-NAV-001 · F-NAV-002 · F-NAV-006(+전체).

## 3. 영향 범위 선별 · 검증 명령

단계의 작업 전후에는 Git Diff와 매핑으로 영향 범위를 확정하고 그 테스트만 먼저 돌린다. 확정할 수 없으면 전체, 병합 전에는 늘 전체 회귀.

| 하는 일 | 명령 (PowerShell, `bakerydemo`에서 한 줄씩) |
|---|---|
| 바뀐 파일 → 돌릴 테스트 보기 | `.\.venv312\Scripts\python.exe harness\select_tests.py --base <기준점>` |
| 고른 테스트 실행 | `.\.venv312\Scripts\python.exe harness\select_tests.py --base <기준점> --run` |
| 매핑에 빠진 코드 파일 | `.\.venv312\Scripts\python.exe harness\select_tests.py --check` |
| 전체 회귀 | `.\.venv312\Scripts\python.exe manage.py test` |
| ID 검사 | `.\.venv312\Scripts\python.exe manage.py test tests.test_ids` |
| 점검 | `.\.venv312\Scripts\python.exe manage.py check` · `makemigrations --check --dry-run` · `-m pip check` |
| 원본에서 같은 테스트 | `.\.venv312\Scripts\python.exe harness\select_tests.py --on-original`(순서 안내) |

## 4. 단계 진입 · 리뷰 규칙

1. 단계 시작 전: 선행 조건 확인 → `select_tests.py`로 영향 범위 선별 → 기준점 확인.
2. 단계 작업 후: 선별 테스트 → 전체 회귀 → `review-diff`(단계 번호 · 기준점을 붙여 부른다).
3. 리뷰 결과는 `docs/REVIEW_LOG.md`에 한 절로 **누적**한다. 「필수 수정」이 없고 완료 조건이 참일 때만 다음 단계로 간다.
4. 테스트 통과가 목적이 아니다. 기능 명세 · 기대값을 임의로 바꾸지 않는다. 달라진 줄은 `notes/decisions.md`에 사람이 정한 것으로 남긴다.
5. 매핑이 낡거나 빠진 것을 발견하면 그 단계에서 보고하고 같은 작업에서 고친다.

## 5. 단계 기록 양식 (실행 · 검증 · 리뷰)

단계를 끝낼 때마다 아래를 채워 `docs/REVIEW_LOG.md`에 붙인다(리뷰 양식은 그 파일에 있다).

| 항목 | 기록 |
|---|---|
| 단계 · 날짜 · 기준점 | |
| 작업한 파일(`git diff --name-only`) | |
| 영향 범위 선별 결과(기능 ID · 테스트 ID · 전체가 된 까닭) | |
| 선별 테스트 결과 / 전체 회귀 결과(요약 줄 그대로) | |
| 통과 · 실패 · 미실행 | |
| 기능 보존 여부와 근거 | |
| 달라진 점과 사람이 정한 것(`decisions.md` 번호) | |
| 잔여 위험(추측 포함) | |
| 리뷰 결론과 다음 단계 진입 여부 | |

## 6. 9단계(단계별 검증 · 리뷰)에서 할 일

올린 코드는 그대로 두고 아래를 한다(Notion 지시문 9단계 = 하네스로 단계적 검증 · 리뷰).

1. 새 테스트(기능 ID 46개 · 테스트 ID)를 원본과 새 판에서 모두 돌려 확인한다 → 새 기준점 태그(`baseline-tests2`).
2. 단계 1~5를 한 줄씩 단계별로 검증한다: 단계마다 `git diff <기준점> -- <변경 범위>`로 범위를 확인하고 선별 테스트와 전체 회귀를 돌린다.
3. 단계마다 `review-diff`를 부르고 결과를 `docs/REVIEW_LOG.md`에 쌓는다.
4. 최종 전후 비교를 `notes/report.md`에 갱신한다.
