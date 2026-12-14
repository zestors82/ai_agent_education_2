# 판단 기록 — 올리는 동안 정한 것과 까닭

한 줄 = 판단 하나. 「정한 사람」이 Claude인 줄은 사람이 읽고 받을지 정한다(받지 않으면 되돌린다).

| # | 무슨 일이 있었나 | 정한 것 | 까닭 | 정한 사람 |
|---|---|---|---|---|
| 1 | 새 가상환경 `.venv312`(키트 Python 3.12.16)를 만들고 `wagtail 8.1.1` · `Django 6.1.4`를 깔았다. `pip check` 충돌 없음 | `requirements/base.txt`를 `Django>=6.0,<7` · `wagtail>=8.1,<8.2` · `wagtail-modeladmin>=2.5,<3` · `django-debug-toolbar>=9,<10` · `django-dotenv==1.4.2`로 바꿨다 | 목표 판. Django는 8.1.1이 요구하는 `>=5.2` 중 목표인 6대로 받았다(설치된 것은 6.1.4) | Claude(사람 확인 필요) |
| 2 | `wagtailfontawesome 1.2.1`이 Wagtail 8과 맞지 않는다(`wagtail.wagtailcore` import 실패, `pkg_resources` 필요) | 패키지를 빼고, 원본이 쓰던 같은 FontAwesome 4.7 CSS · 글꼴 파일을 `bakerydemo/static/wagtailfontawesome/`로 그대로 가져와 `head.html`이 정적 파일로 부른다 | 푸터의 아이콘(`fa fa-github` 등)이 화면에서 그대로 보여야 한다. 대안(`wagtail-font-awesome-svg`)은 아이콘 클래스가 달라 화면이 바뀔 수 있다 | Claude(사람 확인 필요) |
| 3 | 코드 import · API가 없어졌다 | `wagtail.core.*` → `wagtail.*`, `edit_handlers` → `panels`, `StreamFieldPanel` · `ImageChooserPanel` · `SnippetChooserPanel` · `PageChooserPanel` → `FieldPanel`, `wagtail.contrib.modeladmin` → `wagtail_modeladmin`(별도 패키지), 검색 `Query`는 `wagtail.contrib.search_promotions.models`에서 가져온다 | 같은 동작을 하는 새 이름으로 바꿨다. 옛 마이그레이션 파일의 import 경로(`wagtail.core.fields` · `blocks`)도 새 경로로 바꿨다(동작 같음) | Claude |
| 4 | 새 판이 요구하는 마이그레이션 | `base 0007` · `blog 0004`를 `makemigrations`로 만들었다(폼 필드 · 태그 FK 정의의 변화) | 빠진 마이그레이션이 없어야 한다(`makemigrations --check` 변경 없음) | Claude |
| 5 | 예제 데이터(fixture)가 새 판의 모델과 맞지 않아 `load_initial_data` · 테스트 DB 로딩이 실패했다 | fixture의 모델 이름 `wagtailsearch.query(dailyhits)` → `wagtailsearchpromotions.*`, `GroupPagePermission.permission_type` → `permission`(자연키 `add_page` 등), 페이지 31건에 `locale: 1` 추가 | 데이터 내용은 그대로이고 새 스키마의 이름만 맞췄다. 페이지 · 이미지 수는 같다(테스트 `data_counts` 통과) | Claude(사람 확인 필요) |
| 6 | **검색 결과가 원본과 다르다** — `/search/?q=bread`: 원본은 Bread: Bagel · Black bread(블로그는 Bread and Circuses 순), 새 판은 Bread: Black bread만이고 블로그 순서가 다르다 | **A: 새 판의 동작을 받는다.** 사람이 정했다. 기대값 `tests/expected/search_bread.json`에서 Bagel 줄(링크 1 · 글 2줄)을 빼고, `tests/test_features.py`의 `test_search_results`가 확인하는 빵 목록에서 「Bagel」을 뺐다(블로그 순서는 새 판도 원본과 같아 그대로다). 이 둘만 `baseline-tests` 뒤에 바뀐 테스트 파일이다. (기능 ID로 테스트를 재구성하며 새로 뽑은 `tests/expected/search_page_far.json`(`q=bread&page=99`)도 같은 Bagel 줄을 같은 방식으로 뺐다 — 같은 결정의 적용) | 원인: 원본 검색 색인(Wagtail 2.16 DB 백엔드)에 다른 종류 객체(내용 「Rye Bread」, content_type 2)가 Bagel 페이지와 같은 `object_id` 39로 들어 있어 Bagel이 우연히 걸린다(id 충돌 — 원본의 버그). 새 판은 이를 고쳐 Bagel을 걸지 않는다. 사람이 새 동작을 받기로 했다. 기대값은 사람이 정한 결정에 따라 Claude가 편집 도구로 고쳤다 | 사람(A 선택) |

| 7 | 실제 DB 올리기: `migrate` 중 `auth` 권한 이름 변경(`add_pagerevision` → `add_revision` 등 4건)이 충돌해 멈췄다(마이그레이션 자체는 모두 적용된 뒤의 `post_migrate` 단계) | 새 판이 이미 만든 `*_revision` 권한은 두고, 옛 `*_pagerevision` 권한 4건(id 145~148, 그룹 · 사용자에 걸린 것 0건)만 지운 뒤 `migrate`를 다시 돌려 끝냈다 | Django가 「수동으로 풀라」고 한 충돌이고, 지운 권한은 아무에게도 걸려 있지 않았다. 백업(`..\bakerydemodb.before`)이 있다 | Claude(사람 확인 필요) |
| 8 | 같은 `migrate`에서 검색어 통계(`wagtailsearch_query` · `querydailyhits`)가 사라졌다 — Wagtail 6.0이 옛 테이블을 지우고 복사 단계를 비웠다(마이그레이션 `wagtailsearchpromotions.0004`의 주석). 올리기 전 7건 | 원래 예제 데이터의 3건(id 1~3: chocolate · london · circus + 날짜별 조회 3건)을 백업에서 새 테이블로 되돌렸다. 나머지 4건(bread · nonexistentzzz · anadama · reykjavik, 2026-12-14)은 이 챌린지에서 내가 원본 서버에 검색해 생긴 기록이라 되돌리지 않았다 | `notes/gap.md`에는 이 손실을 적지 못했다(교안이 말하는 「지워지는 데이터」). 페이지 · 이미지 · 문의에는 영향이 없다 | Claude(사람 확인 필요) |
| 9 | `manage.py check`의 경고 `wagtailadmin.W003`(`WAGTAILADMIN_BASE_URL` 미정의). 설정 `BASE_URL`(`settings/dev.py:8` · `production.py:34`)은 옛 이름이다. 소급 리뷰(단계 1 · 2 · 3)가 모두 짚음 | **사람이 정한다.** 선택지: ① `dev.py`에 `WAGTAILADMIN_BASE_URL = BASE_URL`을 더한다 ② 오류가 아니고 관리 화면 알림 메일 주소에만 영향이라 그대로 둔다 | 완료 조건이 「오류 0」이라 필수는 아니다. 관리 화면은 범위 밖이다. 원본에도 있었는지는 확인하지 못함(추측) | 미정 |
| 10 | `-Wa`로 돌리면 `RemovedInDjango2028Warning: The EMAIL_BACKEND setting is deprecated. Migrate to MAILERS`가 1건 남는다(`settings/dev.py:5` · `production.py:31`). 단계 2 소급 리뷰가 찾음 | **사람이 정한다.** 선택지: ① 단계 2의 변경 범위에 `settings/dev.py`를 넣어 `MAILERS`로 옮긴다 ② Django 2028까지 둔다 | 지금은 문의 메일 테스트(F-CONTACT-004)가 통과한다. 단계 2의 완료 조건 「앱 코드의 지원 중단 경고 0」만 이 1건으로 미달이다 | 미정 |
| 11 | `settings/base.py:151`에 `USE_L10N = True`가 남아 있다(Django 5.0에서 제거된 설정). 공식 문서 조사(`docs/RESEARCH_DOCS_MCP.md`)가 알림 | **사람이 정한다.** 지우면 동작은 같다(추측) | 테스트에 영향이 없고 새 판이 무시한다. 범위 밖(`production.py`의 `STATICFILES_STORAGE` · `DEFAULT_FILE_STORAGE`도 같은 종류) | 미정 |

## 6번 선택지

- A. 새 판의 동작을 받는다 → 기대값 `tests/expected/search_bread.json`을 사람이 고친다(Bagel 줄 삭제 · 블로그 순서). 「유저가 쓰는 기능이 그대로」에서 「검색 결과의 Bagel 항목」과 「순서」가 달라진다는 점을 받아들이는 것이다.
- B. 원본 동작을 재현한다 → 검색 뷰가 id 충돌을 일부러 되살려야 해서 올리는 목적(현행화)과 맞지 않고, 순서까지 맞추려면 새 검색 엔진 내부를 거슬러야 한다(**추측**: 현실적이지 않다).
- C. 멈춘다 → 다른 15개는 통과한 상태로 둔다.
