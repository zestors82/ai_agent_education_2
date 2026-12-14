# 전후 비교 보고 — bakerydemo를 Wagtail 8.1 · Django 6 · Python 3.12로 올린다

**결론(2026-12-14 갱신):** 기능 ID 46개 기준으로 재구성한 테스트 51개(기능 47 + ID 검사 4)가 목표 판에서 모두 통과하고, 원본에서는 49개가 통과한다(나머지 2개는 받기로 한 Bagel 차이). 데이터(페이지 31 · 이미지 37 · 문의 1)가 그대로다. 달라진 것은 검색 결과의 Bagel 한 줄(원본의 id 충돌 버그, 사람이 받음)과 검색어 통계 4건(내 테스트 기록, 되돌리지 않음)이다. 일부러 깨 보기 38개를 모두 잡았고, 로드맵 단계 1~5를 단계별로 리뷰해 필수 수정 0건이다(`docs/REVIEW_LOG.md`). 정해야 할 설정 3건이 남았다(`notes/decisions.md` 9 · 10 · 11번: `WAGTAILADMIN_BASE_URL` · `EMAIL_BACKEND` → `MAILERS` · `USE_L10N`). 올린 결과는 `10a3385`(태그 `upgraded`), 테스트 · 문서 체계는 `f1c15ce`(태그 `baseline-tests2`)에 커밋했다.

> 아래 표는 처음 올린 시점(테스트 17개)의 전후 값이다. 테스트 수와 기능 ID는 위 결론이 최신이다.

## 완료 조건

| 구분 | 항목 | 원본(2022) | 지금 | 근거(명령 출력) |
|---|---|---|---|---|
| 판 | Python | 3.10.22 | 3.12.16 | `.\.venv312\Scripts\python.exe --version` → `Python 3.12.16` |
| 판 | Wagtail · Django | 2.16.3 · 4.0.10 | 8.1.1 · 6.1.4 | `pip show wagtail django` → `Version: 8.1.1` · `Version: 6.1.4` |
| 판 | 의존성 충돌 | — | 없음 | `pip check` → `No broken requirements found.` |
| 앱 점검 | `manage.py check` | — | 문제 없음(안내성 경고 1건: `WAGTAILADMIN_BASE_URL` 미정의) | `System check identified 1 issue (0 silenced).` |
| 마이그레이션 | 빠진 것 | — | 없음 | `makemigrations --check --dry-run` → `No changes detected` |
| 기능 | 기능 중심 테스트 | 17개 통과(`baseline-tests`) | 17개 통과 | `.venv312`의 `manage.py test` → `Ran 17 tests` · `OK` |
| 기능 | 지원 중단 경고 | — | 앱 코드의 경고 없음 | `manage.py test -Wa` → Wagtail 내부 `ResourceWarning`(임시 파일)만 |
| 화면 | keep.md의 화면 | 원본 기대값 `tests/expected/` | 실제 DB 기준 같음(404 화면 제외) | `real_db_check.py`: 같음 19 · 다름 1(`error_404` — 이 검사는 `DEBUG=True`라 기술 404 화면이 나온 것, 테스트에서는 같음) |
| 화면 | ☰ 메뉴 | 단추를 누르면 열림 | 새 서버(8041)에서 375px 폭으로 눌러 열림(Breads · Locations · Blog · Gallery · Contact Us · About) | 브라우저로 직접 확인 |
| 화면 | 푸터 FontAwesome 아이콘 | 글꼴로 그려짐 | 같음(`font-family: FontAwesome`, 글꼴 `loaded`) | 브라우저 JS 확인 |
| 데이터 | 페이지 · 공개 · 이미지 · 문의 | 31 · 31 · 37 · 1 | 31 · 31 · 37 · 1 | `counts.py bakerydemodb`(전후 같음) |
| 데이터 | 빵 · 블로그 · 매장 · 영업시간 · 사람 · 태그 | 11 · 6 · 6 · 42 · 4 · 13 | 11 · 6 · 6 · 42 · 4 · 13 | 같음 |
| 데이터 | 검색어 통계 | 7건(예제 3 + 내 검색 4) | 3건(예제 3 복원) | `decisions.md` 8번 |
| API | `/api/v2/pages/` · `images` · `documents` | 기대값 | 같음(실제 DB 기준) | `real_db_check.py` 같음 |
| 검색 | `q=bread`의 빵 항목 | Bagel · Black bread | Black bread | `decisions.md` 6번(사람이 A로 받음) |

## 달라진 줄 — 유저가 보는 결과가 달라진 것

| # | 달라진 것 | 유저에게 | 받을지 |
|---|---|---|---|
| 6 | 검색 `bread`에서 빵 항목 Bagel이 빠진다 | 보인다 — 검색 결과 한 줄 | 사람이 받기로 함(원본의 id 충돌 버그) |
| 7 | 옛 `*_pagerevision` 권한 4건 삭제(걸린 사람 0명) | 안 보인다(관리 화면 내부) | 확인 필요 |
| 8 | 검색어 통계 중 내 테스트 기록 4건을 되돌리지 않음 | 안 보인다(관리 화면의 인기 검색어) | 확인 필요 |
| 2 | FontAwesome을 패키지에서 정적 파일로 바꿈 | 안 보인다(같은 4.7 CSS · 글꼴) | 확인 필요 |

## 직접 확인하지 못한 것(추측)

- 관리 화면(`/admin/`)은 범위 밖이라 열어 보지 않았다. 블록의 `icon="fa-paragraph"` · `fa-s15` 이름은 새 관리 화면에 없는 아이콘일 수 있다(추측).
- 외부 연동 API는 테스트와 실제 DB 기준으로만 비교했다. 8041 서버로 JSON을 직접 열어 보지 않았다.
- 문의 폼을 실제 DB에 보내 보지는 않았다(문의 수 1건을 지키려고). 테스트 DB에서만 보냈다.
- 마이그레이션이 한꺼번에 돈 뒤의 본문(StreamField) 데이터는 화면 테스트(빵 · 블로그 · 매장 · 소개 · 갤러리)로만 확인했다.

## 읽을 곳

- `notes/decisions.md`(판단 8건과 까닭) · `tests/expected/search_bread.json`(바뀐 기대값)
- 바뀐 앱 파일: `git diff`(25개 파일, 새 파일: 마이그레이션 2개 · `static/wagtailfontawesome/` · `notes/decisions.md`)
- 백업: `..\bakerydemodb.before`(올리기 전 DB, 해시가 올리기 직전 DB와 같음)
