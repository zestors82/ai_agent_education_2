# bakerydemo 현대화 챌린지

2022년에 멈춘 Wagtail 사이트(bakerydemo 64a1021)를 현행 판으로 올린다. 유저가 쓰는 기능은 그대로 둔다. 답과 보고는 한국어로 쓴다.

## 목표

- 목표 판: Wagtail 8.1 · Django 6 · Python 3.12. 한 번에 올린다(판을 하나씩 올릴 수 없다 — `notes/gap.md`).
- 지킬 것: `notes/request.md`의 여덟 줄과 `notes/keep.md`의 줄마다. 기준은 「옳은 동작」이 아니라 2022년 원본(태그 `legacy-start`, 원본 가상환경 `.venv`)이 실제로 내는 결과다. 원본의 버그도 지키고 표시만 한다.
- 범위: 유저가 쓰는 화면과 외부 연동 API(`/api/v2/…`). 관리 화면(`/admin/`)과 `requirements/production.txt`는 범위 밖이다(앱 로딩을 막는 것만 고친다).
- 올리는 일의 기록: `notes/problems.md`(풀 문제) · `notes/gap.md`(차이 분석) · `harness/CONTRACT.md`(검증 기준) · 막혔을 때의 판단은 `notes/decisions.md`.

## 실행 환경

가상환경을 활성화하지 않고 가상환경의 Python을 경로로 부른다. 명령은 이 `bakerydemo` 폴더(저장소 맨 위)에서 실행한다. 아래는 Windows PowerShell 표기다(Git Bash는 `.venv/Scripts/python.exe`).

| 하는 일 | 명령 |
|---|---|
| 원본 서버(2022 판) | `.\.venv\Scripts\python.exe manage.py runserver 8040` |
| 원본 테스트 | `.\.venv\Scripts\python.exe manage.py test` |
| 새 서버(목표 판) | `.\.venv312\Scripts\python.exe manage.py runserver 8041` |
| 새 판 테스트 | `.\.venv312\Scripts\python.exe manage.py test` |
| Django 점검 | `.\<가상환경>\Scripts\python.exe manage.py check` |
| 빠진 마이그레이션 | `.\<가상환경>\Scripts\python.exe manage.py makemigrations --check --dry-run` |
| 설치된 판 | `.\.venv312\Scripts\python.exe -m pip show wagtail django` |
| 새 가상환경 만들기 | `& (Get-ChildItem ..\.tools\python\cpython-3.12.16-*\python.exe).FullName -m venv .venv312` |

- 새 가상환경은 `.venv312`다. 원본 가상환경 `.venv`와 태그 `legacy-start`는 건드리지 않는다.
- 셸 명령은 한 줄에 하나씩 실행한다. `;` · `&&`로 다른 명령을 이어 붙이지 않는다.
- 이 `bakerydemo` 폴더 밖에 파일을 만들지 않는다. 단, 실제 DB 백업만 저장소 밖(`..\bakerydemodb.before`)에 둔다.
- 설치(`pip install` · `kituv.py`)와 가상환경 만들기는 실행 전에 사람에게 묻는다.

## 폴더

| 폴더 | 역할 | Claude 권한 |
|---|---|---|
| `notes/` | 기록: 요청 · 체크리스트 · 차이 분석 · 문제 · 판단 · 보고 | 묻지 않고 쓴다 |
| `tests/` | 기능 중심 테스트 | 테스트는 한 번에 만들고 기준점 커밋 뒤에는 고치지 않는다 |
| `tests/expected/` | 원본이 실제로 낸 출력(기대값) | **고치지 않는다.** 기능 중심 테스트를 만들 때 원본에서 한 번만 쓴다 |
| `harness/` | 검증 기준(`CONTRACT.md`) | 묻고 고친다 |
| `requirements/` · `requirements.txt` | 의존성 | 묻고 고친다 |
| `.claude/` · `CLAUDE.md` | 스킬 · 권한 · 규칙 | 묻고 고친다 |
| `bakerydemo/` | 앱 코드(models · templates · settings · urls) | 목표 판으로 올릴 때 고친다(테스트가 통과할 때까지) |
| `bakerydemodb` | 실제 DB | 올리기 전에 저장소 밖에 복사해 둔 뒤에만 올린다. 되돌릴 때는 복사본으로 |
| `.venv/` | 원본 가상환경 | **바꾸지 않는다** |

## 공통 규칙

- 목표 판으로 한 번에 올린다. 새 가상환경에 목표 판을 설치하고, 기능 중심 테스트가 모두 통과할 때까지 고친다.
- 테스트가 실패하면 테스트와 기대값(`tests/expected/`)은 두고 멈춘다. 원인부터 보고하고, 기대값을 고치는 것은 사람이 정한다(새 판이 원본의 버그를 고쳐 결과가 달라진 경우도 마찬가지다).
- 테스트는 유저가 보는 결과(글자 · 순서 · 링크 · 응답 코드)로 확인한다. HTML의 세부나 화면 뒤의 부품이 바뀌어도 깨지지 않게 쓴다. 시각에 따라 바뀌는 값은 시각을 고정한다.
- 파일은 편집 도구로만 고친다. 명령(셸 · 스크립트)으로 파일을 쓰지 않는다.
- 커밋과 태그는 내가 한다. 요청받지 않으면 `git commit` · `git tag` · `git push`를 하지 않는다.
- 내가 정한 판단(예: 원본 동작을 재현할지, 기대값을 고칠지)은 `notes/decisions.md`에 까닭과 함께 한 줄씩 적는다.
- 직접 확인하지 못한 것은 「추측」이라고 쓴다.

## 스킬

`.claude/skills/<이름>/SKILL.md`. 사람이 부르는 스킬(`analyze-cause` · `feature-tests` · `fix-issue` · `review-diff`)은 이 저장소에 맞게 옮겼다. 이 파일에 없는 규칙을 가리키거나 어긋나면 채우지 말고 알린다.

## 보고 형식

1. 결론 한 줄
2. 표 하나: 구분 | 항목 | 결과 | 근거(파일:줄 또는 명령 출력)
3. 읽을 곳: 이번에 바꾼 기록 · 파일
4. 사람이 판단할 것(1~3줄)

테스트 결과는 명령 출력의 요약 줄을 그대로 붙인다. 확인하지 못한 것은 「추측」이라고 쓴다.
