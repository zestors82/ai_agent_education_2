# 문제 기록 — 올리기를 막는 것과 기능을 깨뜨릴 수 있는 것

`notes/gap.md`의 차이 분석에서 「올리기를 막는 줄」과 「`notes/keep.md`의 기능을 깨뜨릴 수 있는 줄」만 문제로 올렸다. 초안이다 — 무엇을 올릴지는 사람이 고른다.
문제마다: 무엇이 막나/깨질 수 있나 · 근거 · 완료 상태(풀렸다고 볼 상태) · 확인 방법.

## 서로 얽혀 함께 풀어야 하는 것

- 문제 1(패키지)을 풀려면 문제 2 · 3 · 4의 코드를 같이 고쳐야 새 판이 뜬다. 한 번에 올리는 이유다(판을 하나씩 올릴 수 없다).
- 문제 5(프런트)는 코드와 독립이라 따로 확인한다.

## 문제 1 — 패키지 판이 서로 묶여 새 판을 설치할 수 없다

- 무엇이 막나: `requirements/base.txt`가 Django 4.0 · Wagtail 2.16 · debug-toolbar 3.x로 묶였고, 설치 목록 38개가 2022년 범위다. Wagtail 8.1.1은 Python 3.11 이상 · Django 5.2 이상을 요구하고, Pillow 9.5.0에는 Python 3.12용 설치 파일이 없다
- 근거: gap.md P1 · P2 · P3 · P4 · P5 · P6 · P7
- 완료 상태: 새 가상환경(Python 3.12)에 Wagtail 8.1 · Django 6이 깔리고 `pip check`가 충돌을 알리지 않는다. `requirements/base.txt`가 새 판 범위로 바뀐다
- 확인 방법: `.\.venv312\Scripts\python.exe -m pip show wagtail django` → Wagtail 8.1 · Django 6, `--version` → 3.12, `pip check` 통과

## 문제 2 — 옛 import · API가 새 판에 없어 앱이 뜨지 않는다

- 무엇이 깨지나: `wagtail.core.*` · `wagtail.admin.edit_handlers` · `StreamFieldPanel` · `SnippetChooserPanel` · `wagtail.contrib.modeladmin`이 없어져 모델 · 설정 · URL 로딩이 실패한다. `INSTALLED_APPS`의 `wagtail.core`도 바뀐다
- 근거: gap.md C1 · C2 · C4 · C6 · C9
- 완료 상태: `manage.py check`가 오류 없이 끝나고 서버가 뜬다. 옛 경로가 코드에 남지 않는다
- 확인 방법: `.\.venv312\Scripts\python.exe manage.py check` → 문제 없음, `grep wagtail.core` 0건

## 문제 3 — 본문(StreamField) 저장 방식과 마이그레이션

- 무엇이 깨지나: 모델 7곳의 `StreamField` 선언이 새 판의 형식과 다르고, Wagtail 2.16 → 8.1 마이그레이션이 한꺼번에 돈다. 데이터가 변환 중 깨지면 빵 · 블로그 · 매장 · 소개 · 갤러리 본문이 달라진다
- 근거: gap.md C3 · D1
- 완료 상태: 마이그레이션이 오류 없이 돌고, 빠진 마이그레이션이 없으며, 본문이 원본과 같은 글로 보인다
- 확인 방법: `manage.py makemigrations --check --dry-run` → 변경 없음, `manage.py migrate`(복사본 DB) 성공, 화면 비교(`tests/expected/`)

## 문제 4 — 검색과 검색 색인

- 무엇이 깨지나: `Query` · `search_promotions` API와 검색 색인이 바뀌어 검색 결과가 달라지거나 비어 보일 수 있다
- 근거: gap.md C5 · D2
- 완료 상태: `q=bread` · `q=anadama` · `q=reykjavik` · 없는 단어의 결과가 원본과 같다
- 확인 방법: keep.md 「검색」의 정답 데이터셋 네 줄을 테스트로 확인

## 문제 5 — 지원이 끝난 프런트(jQuery 1.12 · Bootstrap 3 JS · IE용 스크립트)

- 무엇이 깨질 수 있나: ☰ 메뉴 접기 · 드롭다운이 jQuery 1.12.4 · bootstrap.js 3.3.7에 기댄다. 올리면서 JS를 바꾸면 모바일 메뉴가 안 열릴 수 있다
- 근거: gap.md F1 · F2 · F3 · F5
- 완료 상태: 좁은 화면에서 ☰를 누르면 메뉴가 열리고, 화면(글자 · 순서 · 링크)이 원본과 같다
- 확인 방법: 브라우저에서 창을 좁혀 ☰ 단추로 메뉴를 연다. 테스트는 메뉴 마크업(단추 · 메뉴 항목)이 같은지까지
- 비고: 이 문제는 「올린다」가 아니라 「그대로 두거나 최소 교체」를 정해야 한다. 보안 이유가 있어 교체를 권하지만 화면이 달라지면 안 된다. 사람이 정한다

## 문제 6 — 테스트가 0개다

- 무엇이 깨질 수 있나: 올리다 깨져도 알려 줄 것이 없다
- 근거: 교안 1부 · 저장소에 `tests` 없음
- 완료 상태: `notes/keep.md`의 줄마다 기능 중심 테스트가 있고, 원본(`.venv`)에서 모두 통과한다
- 확인 방법: `.\.venv\Scripts\python.exe manage.py test` → 모두 통과(원본 기준)

## 올리지 않은 줄

- gap.md P8(`requirements/production.txt`): 운영 배포용 고정이고 이 챌린지의 범위(유저 화면 · API)가 아니다
- gap.md P7(`setuptools==81.0.0`): 새 판에서는 필요 없을 것이다(추측). 문제 1을 풀면 사라진다
- gap.md C7 · C8(`wagtail.locales` 앱 이름 · `DEFAULT_AUTO_FIELD`): 문제 2 · 3을 풀며 확인한다. 별도 문제로 올리지 않는다
- gap.md C10(Django 6에서 없어진 API): 앱 코드에서 해당 사용을 찾지 못했다(문제 없음)
- 관리 화면 동작: 범위 밖. 단 문제 2의 C4처럼 앱 로딩이 막히면 고친다
