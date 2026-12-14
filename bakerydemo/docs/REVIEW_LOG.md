# 리뷰 누적 기록

단계별 코드 리뷰(`review-diff`)의 결과를 이 한 파일에 **위에서 아래로 쌓는다**(지우거나 고치지 않는다). 완료 조건을 채운 뒤에만 다음 단계로 간다(`docs/ROADMAP.md`). 규칙은 CLAUDE.md 「보고 형식」을 따른다.

## 기록 양식 (복사해서 쓴다)

```markdown
## 단계 N — <이름> (<날짜>, 기준점 <태그 · 커밋>)

**결론:** 필수 수정 N건 · 참고 N건 · 다음 단계 <진입 가능 / 불가>

| 구분 | 항목 | 결과 | 근거 |
|---|---|---|---|
| 범위 | | | |
| 기능 보존 | | | |
| 단계 완료 | | | |
| 일반성 | | | |
| 매핑 | | | |

**테스트 실행 현황**

| 구분 | 통과 | 실패 | 미실행 | 명령 · 출력 요약 줄 |
|---|---|---|---|---|
| 선별(영향 범위) | | | | |
| 전체 회귀 | | | | |

**지적**

| 구분 | 파일:줄 | 내용 | 고칠 방법 | 처리(고침 / 사람이 받음 / 보류) |
|---|---|---|---|---|

**Git Diff 요약:** <바뀐 파일 수 · 핵심 파일>  **변경 사유:** <한 줄>  **기능 보존:** <예 / 아니오 — 근거>  **잔여 위험:** <확인하지 못한 것>
```

---

> 이 기록은 로드맵 단계별 리뷰다. 올리기는 한 커밋(`10a3385`, 태그 `upgraded`)으로 끝난 뒤였고, 이 기록은 단계 1~5의 변경을 로드맵 단계별로 나눠 `legacy-start` 기준으로 다시 검증한 것이다. 한 커밋이라 단계 단위 diff는 경로를 좁혀서 봤다(`git diff legacy-start upgraded -- <단계 범위>`). 단계 1~3은 `review-diff`(이 대화를 모르는 서브에이전트)의 결과이고, 단계 4~5는 diff가 없는 확인 단계라 `review-diff`를 쓰지 않고 명령 출력으로 기록했다. 기준점 `baseline-tests2`(f1c15ce) 뒤 앱 코드 변경은 없다(`git diff upgraded baseline-tests2 -- bakerydemo` 빈 출력).

## 단계 1 — 의존성 판과 새 가상환경 (2026-12-14, 기준점 legacy-start)

**결론:** 필수 수정 0건 · 참고 4건 · 다음 단계 진입 가능

| 구분 | 항목 | 결과 | 근거 |
|---|---|---|---|
| 범위 | `requirements/` · `setup/` | 통과 — `requirements/base.txt`만 바뀜(5줄 교체) | `git diff legacy-start -- requirements setup` |
| 범위 | `tests/` · `tests/expected/` | 통과 — 기준점 이후 변경 없음 | `git diff baseline-tests2 --stat -- tests` 빈 출력 |
| 범위 | 원본 `.venv` | 확인 불가(추측) — git이 무시하는 폴더 | 시각만 확인 |
| 단계 완료 | Python · wagtail · django · 충돌 | 통과 | 3.12.16 · wagtail 8.1.1 · Django 6.1.4 · `pip check` 충돌 0 |
| 단계 완료 | 마이그레이션 · 점검 | 통과(점검 경고 1) | `makemigrations --check` 변경 없음 · `check` 1 issue(W003) |
| 기능 보존 | 전체 테스트 | 통과 | `Ran 51 tests` · `OK` |
| 일반성 | `base.txt` 변경 | 통과 — 판 범위와 패키지 교체만 | 값에 맞춘 분기 없음 |
| 매핑 | 영향 범위 선별 | `requirements/*`는 공용 코드라 전체 | `select_tests.py --base legacy-start` |

**테스트 실행 현황:** 선별 없음(전체) — 전체 회귀 51개 통과 · 실패 0 · 미실행 0.

**지적:** 참고 — ① `WAGTAILADMIN_BASE_URL` 미정의(W003, 단계 2 영역 → `decisions.md` 9번) ② `select_tests.py`가 cp949 콘솔에서 `—` 출력으로 죽음(→ 이 기록과 같은 날 고침) ③ 한 커밋이라 단계별 diff를 경로로 좁혀야 함(위 안내) ④ `requirements/production.txt`는 2022년 판 그대로(범위 밖, 의도에 맞음).

**Git Diff 요약:** `requirements/base.txt` 1개 · **변경 사유:** 목표 판 범위 · **기능 보존:** 예(전체 통과) · **잔여 위험:** 원본 `.venv` 불변은 git으로 못 봄(추측), 실제 DB는 단계 4에서 확인.

## 단계 2 — 코드 · 설정 이관 (2026-12-14, 기준점 legacy-start)

**결론:** 필수 수정 0건 · 참고 3건 · 다음 단계 진입 가능

| 구분 | 항목 | 결과 | 근거 |
|---|---|---|---|
| 범위 | 바뀐 앱 파일이 변경 범위 안 | 통과 | `git diff legacy-start 10a3385`: base · blog · breads · locations · search의 models · blocks · templatetags · hooks · views, `settings/base.py`, `urls.py`, `head.html` 3줄, `static/wagtailfontawesome/` |
| 범위 | `tests/` · `tests/expected/` · `.venv` | 통과(`.venv`는 추측) | 단계 2 변경에 `tests/expected/` 없음 |
| 범위 | `10a3385` 이후 앱 코드 | 통과 | `git diff 10a3385 f1c15ce -- bakerydemo` 변경 없음 |
| 단계 완료 | 옛 경로 `wagtail.core` 등 0건 | 통과 | `head.html:30`의 이관한 정적 경로 한 줄만 검색에 걸림 |
| 단계 완료 | `check` 오류 0 | 통과(경고 1) | `check` 1 issue(W003) |
| 단계 완료 | 지원 중단 경고 0(`-Wa`) | **미달 1건** | `RemovedInDjango2028Warning: EMAIL_BACKEND`(`settings/dev.py:5`) → `decisions.md` 10번 |
| 기능 보존 | 전체 테스트 · 원본과 화면 값 | 통과 | `-Wa manage.py test` → 51개 `OK`. 사람이 받은 Bagel 차이만 예외 |
| 기능 보존 | 아이콘 글꼴 이관 | 통과 | 새 정적 파일이 원본 패키지 파일과 md5가 같음 |
| 일반성 | 값에 맞춘 코드 | 통과 | 바뀐 줄은 import · 패널 클래스 · 앱 이름뿐 |
| 매핑 | 영향 범위 | 전체(settings · urls · hooks가 공용) | 선별 확인은 cp949 오류로 못 했으나 전체가 정답 |

**테스트 실행 현황:** 선별 없음(공용 코드라 전체) — 전체 회귀 51개 통과 · 실패 0 · 미실행 0.

**지적:** 참고 — ① `-Wa`에 `EMAIL_BACKEND` 지원 중단 경고 1건(범위가 `settings/base.py`뿐이라 `dev.py`는 손대지 않음, 사람이 정함) ② W003 ③ `select_tests.py` cp949(고침).

**Git Diff 요약:** 앱 `.py` 19개(정적 파일 포함) · **변경 사유:** 새 판에서 앱 로딩 · **기능 보존:** 예 · **잔여 위험:** 문의 메일 테스트는 통과하나 `MAILERS` 이관은 안 함.

## 단계 3 — 마이그레이션 · 예제 데이터 (2026-12-14, 기준점 legacy-start)

**결론:** 필수 수정 0건 · 참고 2건 · 다음 단계 진입 가능

| 구분 | 항목 | 결과 | 근거 |
|---|---|---|---|
| 범위 | 앱 쪽 변경 파일 | 통과 — 11개 | `git diff legacy-start upgraded -- bakerydemo/*/migrations bakerydemo/base/fixtures` |
| 범위 | `baseline-tests2`가 앱을 건드렸나 | 아니오 | `git diff upgraded baseline-tests2 --stat -- bakerydemo` 빈 출력 |
| 범위 | `tests/expected/` 기준점 그대로 | 통과 — 삭제된 줄은 Bagel 6줄뿐(사람이 받음) | `decisions.md` 6번 |
| 단계 완료 | `makemigrations --check` | 통과 | `No changes detected` |
| 단계 완료 | 옛 경로 | 0건 | 마이그레이션 import가 `wagtail.blocks` · `wagtail.fields`로 바뀜 |
| 단계 완료 | 데이터 수 | 통과 | `data_counts` 31 · 31 · 37 · 1 |
| 일반성 | fixture 데이터 내용 | 변경 없음 — 바뀐 줄은 세 종류(모델 이름 6 · `permission_type`→`permission` 6건 · `"locale": 1` 31줄)뿐 | `git diff legacy-start upgraded -- bakerydemo/base/fixtures/bakerydemo.json` 전수 |
| 일반성 | 마이그레이션 내용 | 통과 — 새 마이그레이션은 자동 생성 AlterField | 값에 맞춘 분기 없음 |
| 매핑 | 영향 범위 | 전체(마이그레이션 · fixtures가 공용) | `FEATURE_MAP.md` 공용 코드 |

**테스트 실행 현황:** 선별 없음(전체) — 전체 회귀 51개 통과 · 실패 0 · 미실행 0.

**지적:** 참고 — ① W003(설정 단계) ② 새 마이그레이션 두 개가 `makemigrations`로 만들어졌는지는 diff만으로 확인 못 함(추측, 조치 불필요).

**Git Diff 요약:** 마이그레이션 · fixture 11개 · **변경 사유:** 새 스키마 · **기능 보존:** 예 · **잔여 위험:** 실제 DB에 적용된 결과는 단계 4에서 본다.

## 단계 4 — 실제 DB 올리기와 데이터 보존 (2026-12-14, `review-diff` 미실행 — diff 없는 확인 단계)

**결론:** 완료 조건 충족 · 사람이 받은 달라진 점 2건 · 다음 단계 진입 가능

| 구분 | 항목 | 결과 | 근거 |
|---|---|---|---|
| 범위 | 앱 코드 · `.venv` 변경 | 없음 | 이 단계는 `bakerydemodb`(git 무시)만 바꿈 |
| 단계 완료 | 백업 | 있음 | `..\bakerydemodb.before`, 올리기 직전 DB와 SHA-256 같음 |
| 단계 완료 | 전후 수 | 같음 | 페이지 31 · 공개 31 · 이미지 37 · 문의 1 · 빵 11 · 블로그 6 · 매장 6 · 영업시간 42 · 사람 4 · 태그 13 |
| 단계 완료 | 새 서버가 실제 DB로 응답 | 통과 | `real_db_check.py` 같음 19 · 다름 1(`error_404`는 `DEBUG=True` 기술 404), 사이트맵 30 |
| 달라진 점 | 권한 이름 충돌 · 검색어 통계 | 사람이 받음 | `decisions.md` 7 · 8번 |

**잔여 위험:** 관리 화면은 범위 밖이라 열어 보지 않음(추측).

## 단계 5 — 프런트 확인 · 최종 회귀 (2026-12-14, `review-diff` 미실행 — 변경 없는 확인 단계)

**결론:** 완료 조건 충족(정량 7개 · 정성 2개) · 다음 단계 없음

| 구분 | 항목 | 결과 | 근거 |
|---|---|---|---|
| 단계 완료 | ☰ 메뉴 | 열림 — 375px 폭, 메뉴 6개 | 브라우저로 직접 확인(`notes/report.md`) |
| 단계 완료 | 푸터 FontAwesome | 로드됨(`font-family: FontAwesome`) | 브라우저 JS 확인 |
| 단계 완료 | 전체 회귀 | 통과 | `manage.py test` → 51개 `OK` |
| 단계 완료 | 원본에서 같은 테스트 | 49개 통과 · 2개는 받은 Bagel 차이 | 원본 코드를 임시 폴더에 꺼내 원본 `.venv`로 실행 |
| 단계 완료 | 매핑 · ID | 통과 | `select_tests.py --check` 0 · `tests.test_ids` 통과 |
| 단계 완료 | 일부러 깨 보기 | 38개 중 38개 잡음 | `notes/mutation.md` 2차 |

**잔여 위험:** 프런트(jQuery 1.12 · Bootstrap 3 JS)는 그대로라 보안 이유의 교체는 사람이 정한다(`notes/problems.md` 문제 5).
