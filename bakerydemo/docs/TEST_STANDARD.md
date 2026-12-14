# 테스트 구축 기준 — Fixture · Factory · Parameterized

`docs/FEATURE_CHECKLIST.md`의 기능 ID마다 테스트를 만들 때 지키는 공통 기준이다. 이 프로젝트의 기술 스택(Django `TestCase` + Wagtail 예제 데이터 + 화면 · API 응답 비교)에 맞춰 정했다. CLAUDE.md 「테스트 표준」은 이 문서의 요약이다.

## 1. 기술 스택과 기존 구조

- 러너: Django `manage.py test`(unittest). 새 가상환경 `.venv312`와 원본 `.venv`(Python 3.10) 모두에서 돌아야 한다 — 그래서 Wagtail 모델은 `wagtail.models` 경로가 아니라 앱 라벨(`apps.get_model("wagtailcore", "Page")`)로 가져온다.
- 테스트 DB: 빈 DB에 마이그레이션 → 예제 데이터(`load_example_data()`) → 검색 색인. 실제 DB(`bakerydemodb`)는 건드리지 않는다.
- 검증 방식: 화면의 글 · 순서 · 링크 · 응답 코드와 API JSON을 뽑아(`read_page` · `read_menu` · `api_json`) **원본이 낸 기대값**(`tests/expected/<이름>.json`)과 견준다. 기대값은 원본 가상환경으로 한 번만 쓴다(`tests/capture_expected.py`).
- 구조(이 문서로 새로 정한 것): `tests/helpers.py`(Fixture 부품) · `tests/factories.py`(Factory) · `tests/cases/<도메인>.py`(도메인별 테스트 믹스인) · `tests/test_features.py`(믹스인을 모은 하나의 `TestCase`) · `tests/test_ids.py`(ID 검사).

## 2. Fixture — 환경 설정 · 초기화 · 정리

| 기준 | 내용 |
|---|---|
| 한 곳에서 만든다 | 예제 데이터와 화면 수집은 `FeatureTests.setUpTestData`에서 클래스당 한 번만 한다. 테스트 안에서 다시 만들지 않는다 |
| 독립성 | 테스트끼리 상태를 주고받지 않는다. 데이터를 바꾸는 확인(문의 제출 · 페이지 비공개)은 `transaction.atomic()` 안에서 하고 `set_rollback(True)`로 되돌린다 |
| 재현성 | 시각에 기대는 값은 `frozen_now(...)`로 고정한다(`OPEN_NOW` · `CLOSED_NOW`와 경계 시각). 실제 DB · 실제 시각 · 네트워크에 기대지 않는다 |
| 정리 | Django `TestCase`가 테스트마다 롤백한다. 파일을 만드는 테스트는 쓰지 않는다(렌더링은 기존 미디어 파일을 읽기만 한다) |
| 공통화 | 데이터 생성 · 요청 · 결과 뽑기는 `helpers.py`에만 둔다. `read_page` 같은 일을 하는 도우미를 새로 만들지 않는다 |

## 3. Factory — 도메인별 데이터 생성

- 기본은 예제 데이터를 그대로 쓴다. **예제로 만들 수 없는 조건**(비공개 페이지, 정각 경계 시각, 문의 입력 변형)만 `tests/factories.py`의 Factory로 만든다.
- 기본값 + 속성 재정의: `make_contact_payload(**overrides)`처럼 올바른 입력을 기본값으로 두고 바꿀 것만 넘긴다. 같은 데이터를 두 번 만드는 코드를 두지 않는다.
- 의존 관계: 비공개 페이지 확인(`unpublished(slug)`)은 그 페이지가 목록 · 검색 · API · 사이트맵에 미치는 영향을 한 번에 본다(INT 테스트).
- 새 도메인 데이터가 필요하면 먼저 `factories.py`에 같은 일을 하는 것이 있는지 본다.

## 4. Parameterized — 입력과 기대 결과를 한 구조로

- 같은 실행 · 검증 흐름이면 테스트 메서드 하나에 `rows = [(이름, 입력, 기대 결과), ...]`를 두고 `with self.subTest(이름):`으로 돈다. 케이스를 늘릴 때는 행만 더한다.
- 행에는 정상값 · 경계값 · 비정상값 · 누락값을 섞고, 이름에 어느 종류인지 쓴다(예: `"경계: 개점 정각"`).
- 실패 메시지는 숫자마다 단위를 붙인다(예: `"이미지 수(개)"`).
- 기대 결과의 출처: ① 원본이 낸 출력 → `expected/<이름>.json` ② 체크리스트에 적은 값(글자 그대로). 지금 코드가 낸 값을 그대로 베끼는 것은 ①뿐이고, 원본에서 뽑은 것만 허용한다.

## 5. ID 부여 · 주석

- 모든 테스트 위 주석: `# F-{기능 ID} · T-{테스트 ID}`(여러 기능이면 `;`로 잇는다). 테스트 ID는 CLAUDE.md 「이름 규칙」을 따른다.
- TYPE: 지킬 기능 = `FUNC`, 여러 화면에 걸친 연계 = `INT`, 올리면서 달라진 것의 회귀 = `REG`.
- 매핑(`docs/FEATURE_MAP.md`)에 같은 ID가 있어야 한다. `tests/test_ids.py`가 형식 · 중복 · 끊어진 참조를 검사한다.

## 6. 리뷰 · 하네스 검증 대상

다음은 리뷰와 하네스가 확인한다(`review-diff` · `tests/test_ids.py` · `harness/select_tests.py`).

| 위반 | 잡는 곳 |
|---|---|
| ID 형식 · 중복 · 누락 · 끊어진 참조 | `tests/test_ids.py`(자동) |
| 매핑에 없는 테스트 · 코드 파일 | `harness/select_tests.py --check`(자동) |
| `helpers.py`와 같은 일을 하는 새 도우미 | `review-diff`(사람이 읽는 리뷰) |
| 기대값(`tests/expected/`) 변경 | `git diff <기준점> -- tests/`(완료 확인) |
| 구현 세부(쿼리 수 · 함수 이름)를 확인하는 테스트 | `review-diff` |
| 시각 고정 없이 시각에 기대는 테스트 | `review-diff` |

## 7. 두 판에서 도는지 확인하는 법

기준은 「원본에서 통과」다. 작업 트리가 새 판 코드이므로, 원본 확인은 `git archive legacy-start`(또는 `baseline-tests`)를 임시 폴더에 꺼내 새 `tests/`를 복사한 뒤 원본 `.venv`로 `manage.py test`를 돌린다(`harness/select_tests.py --on-original`이 이 순서를 보여 준다). 원본에서 실패하는 테스트는 기대값이나 테스트가 잘못된 것이고, 새 판에서만 실패하는 테스트는 올리면서 달라진 것이다(`notes/decisions.md`로 판단한다).
