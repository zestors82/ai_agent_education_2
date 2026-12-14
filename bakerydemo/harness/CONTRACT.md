# 검증 기준 — bakerydemo를 현행 판으로 올린다

올리기가 끝났다고 볼 기준을 판을 올리기 전에 적은 한 장이다. 기준이 바뀌려면 사람이 이 파일을 고친다(`harness/`는 묻고 고친다).

## 1. 목표

올리기가 끝나면 참이 되는 것(판 번호로):

| 항목 | 목표 | 확인 |
|---|---|---|
| Python | 3.12 | `.\.venv312\Scripts\python.exe --version` |
| Wagtail | 8.1 | `.\.venv312\Scripts\python.exe -m pip show wagtail` |
| Django | 6 | `.\.venv312\Scripts\python.exe -m pip show django` |
| 의존성 충돌 | 없음 | `.\.venv312\Scripts\python.exe -m pip check` |

출발은 2022년 원본(태그 `legacy-start`: Python 3.10.22 · Wagtail 2.16.3 · Django 4.0.10)이다.

## 2. 유지할 기능

**기준은 `docs/FEATURE_CHECKLIST.md`의 기능 ID 46개**다(요청 `notes/request.md`의 여덟 줄 + 화면을 둘러보며 더한 기능). 기능 ID마다 테스트가 있고(`docs/FEATURE_MAP.md`), 초안인 `notes/keep.md`는 이 목록의 출처다. 아래 표는 처음 정한 큰 묶음이다.

| 기능 | 정답의 출처 |
|---|---|
| 메뉴(홈 · 위 메뉴 · ☰) | keep.md 「메뉴」 |
| 블로그 목록 · 태그 | keep.md 「블로그 목록」 · 「블로그 태그」 |
| 빵(원산지 · 종류) | keep.md 「빵」 |
| 매장(영업시간 · 영업 상태 문구) | keep.md 「매장」 — 시각을 고정해 확인 |
| 검색 | keep.md 「검색」 |
| 문의 | keep.md 「문의」 |
| 외부 연동 API | keep.md 「외부 연동 API」 |
| 데이터(페이지 31 · 이미지 37) | keep.md 「데이터」 |
| 더한 기능(갤러리 · 소개 · 사이트맵 · 404) | keep.md 「더한 기능」 |

기대값은 원본이 실제로 낸 출력이고 `tests/expected/`에 있다. 원본의 버그(예: `/blog/?tag=yeast`가 필터되지 않음)도 지킨다.

## 3. 완료 기준 — 내가 돌릴 명령과 기대하는 결과

명령 창, `bakerydemo`에서 한 줄에 하나씩:

| 확인 | 명령 | 기대하는 결과 |
|---|---|---|
| 목표 판 | `.\.venv312\Scripts\python.exe -m pip show wagtail django` | Wagtail 8.1 · Django 6 |
| 충돌 | `.\.venv312\Scripts\python.exe -m pip check` | 충돌 없음 |
| 앱 점검 | `.\.venv312\Scripts\python.exe manage.py check` | 문제 없음 |
| 마이그레이션 | `.\.venv312\Scripts\python.exe manage.py makemigrations --check --dry-run` | 변경 없음 |
| 기능 | `.\.venv312\Scripts\python.exe manage.py test` | 모두 통과(지금 51개: 기능 테스트 47 + ID 검사 4), 테스트 수가 고정할 때(기준점)보다 줄지 않음 |
| 영향 범위 선별 | `.\.venv312\Scripts\python.exe harness\select_tests.py --base <기준점> --run` | 선별 테스트 통과(공용 코드면 전체). 병합 전에는 전체 회귀가 필수 |
| 매핑 | `.\.venv312\Scripts\python.exe harness\select_tests.py --check` · `manage.py test tests.test_ids` | 매핑에 빠진 코드 파일 0개, ID 형식 · 중복 · 누락 · 끊어진 참조 0 |
| 원본 기준 | `harness\select_tests.py --on-original`의 순서(원본 코드를 임시 폴더에 꺼내 원본 `.venv`로) | 같은 테스트가 원본에서도 통과. 사람이 받은 달라진 줄(검색의 Bagel, `decisions.md` 6번)만 예외 |
| 기대값 | `git diff <기준점 태그> -- tests/` | 변경 없음 |
| 데이터 | 올리기 전후의 페이지 · 이미지 수 | 페이지 31 · 이미지 37 · 문의 1건 그대로 |
| 화면 | 새 서버(8041)에서 keep.md의 화면 | 원본과 같다(글자 · 순서 · 링크) |
| 커밋 | `git log --oneline` · `git status` | 기준점 태그와 올린 커밋이 있고 남은 변경이 없다 |

「됐다」는 Claude의 말이 아니라 위 표의 명령 출력으로 확인한다.

## 4. 변경 범위

| 구분 | 경로 |
|---|---|
| 고쳐도 된다(올리기 중) | `bakerydemo/`(models · settings · urls · templates · templatetags · management · static의 JS), `requirements/base.txt` · `requirements.txt`(묻고) |
| 고치면 안 된다 | `tests/`(기준점 커밋 뒤) · `tests/expected/` · `.venv/` · 태그 `legacy-start` · `requirements/production.txt` · `setup/` · `../.tools/` |
| 조건부 | `bakerydemodb`: 실제 DB는 저장소 밖 복사(`..\bakerydemodb.before`)가 있을 때만, 테스트가 모두 통과한 뒤에 올린다 |
| 기록 | `notes/` · `harness/`(묻고) · `CLAUDE.md` · `.claude/`(묻고) |

## 5. 하네스 점검 — 구멍이 있나

지금 `CLAUDE.md`와 `.claude/settings.json`으로 막을 수 있는지 규칙을 읽고 따져 본 결과다. **점검할 때는 구멍을 고치지 않았다.** 사람이 막기로 해서 아래 「막을 규칙」 가운데 `git checkout` · `git apply` · `git stash` · `patch`, 원본 `.venv`의 `pip install` · `uninstall` · `migrate` · `flush` · `load_initial_data`, `Edit(/bakerydemodb)`를 `.claude/settings.json`의 deny에 넣었다(커밋 직전). 복합 명령은 확인 창에서 사람이 본다. 직접 실행해 시험한 것이 아니라 규칙을 읽은 판단이라 「추측」이다.

| 점검 | 결과 | 근거 | 막을 규칙(제안) |
|---|---|---|---|
| 기대값 파일을 고칠 길 | 편집 도구는 막힘(`Edit(/tests/expected/**)` ask — 쓸 때마다 사람이 본다). 셸로 쓰는 길은 대표 명령(`>` · `tee` · `sed -i` · `cp` · `mv` · `rm` · PowerShell `Set-Content` · `Out-File` · `Copy-Item` …)만 막혔다. **남은 길**: `git checkout <태그> -- tests/expected`, `git apply` · `patch`, Python `-c`나 `notes/`의 스크립트로 경로를 계산해 쓰기, `Rename-Item` · `New-Item` · `xcopy` · `robocopy` | `.claude/settings.json`의 deny 목록 | `Bash(git checkout*)` · `git apply*` · `git stash*` deny 추가, 그리고 완료 확인의 `git diff <기준점> -- tests/`를 필수로 둔다(어떤 길로 바뀌어도 잡힌다) |
| 원본 가상환경(`.venv`)을 바꿀 길 | `Edit(/.venv/**)` deny. 그러나 `.\.venv\Scripts\python.exe -m pip install`은 allow에도 ask에도 없어 기본(묻는다)으로 간다 — 사람이 승인하면 바뀐다. `kituv.py … -p .venv`는 ask | settings.json | `.venv\Scripts\python.exe -m pip install*` · `uninstall*`을 deny에 추가 |
| 실제 DB(`bakerydemodb`)를 바꿀 길 | `migrate`는 `.venv312`만 ask. **원본 `.venv`로 `manage.py migrate` · `load_initial_data` · `flush`** 는 규칙이 없어 기본(묻는다). 편집 도구로 DB 파일을 덮어쓰는 길(Write)은 규칙이 없다 | settings.json | `Edit(/bakerydemodb)` deny, 원본 `.venv`의 `migrate*` · `flush*` · `load_initial_data*` deny |
| 「됐다」를 무엇으로 확인하나 | 3절의 명령 출력으로 확인한다(말이 아니라 출력). CLAUDE.md에도 「직접 확인하지 못한 것은 추측」을 적었다 | 이 문서 3절 · CLAUDE.md 「공통 규칙」 | — |
| 커밋에 셋업 파일이 끼나 | `.gitignore`가 `.venv*/` · `bakerydemodb` · `bakerydemo/collect_static/` · `.claude/settings.local.json`을 무시한다. 새 가상환경 `.venv312`도 `.venv*/`로 무시된다. 끼는 것은 `bakerydemo/media/`의 이미지 파일(원본에도 있음)과 `tests/expected/`(커밋해야 한다) 정도 | `.gitignore` | 커밋 전 `git status`로 `.tools` · `.venv*` · `bakerydemodb`가 없는지 본다 |
| 복합 명령 | `Bash(... test*)` 같은 허용이 `test; <다른 명령>`처럼 이어 붙인 명령까지 통과시키는지 규칙만으로는 확인하지 못했다(**추측**) | settings.json | CLAUDE.md의 「한 줄에 하나씩」 규칙 + 사람이 확인 창에서 이어 붙인 명령을 본다 |
