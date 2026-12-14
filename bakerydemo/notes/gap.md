# 차이 분석 — 지금 판(2022 원본)과 목표(Wagtail 8.1 · Django 6 · Python 3.12) 사이

읽은 것: `requirements/base.txt` · `setup/lock-2022.txt` · `bakerydemo/` 코드와 템플릿 · PyPI의 wagtail 8.1.1 메타데이터(`requires_python >=3.11`, `Django>=5.2`). 아직 아무것도 고치지도 설치하지도 않았다.
**추측** 표시는 직접 실행하지 못한 것이다(새 판을 설치해 보기 전이라, 4부에서 설치하며 확인한다).

## 1. 패키지(올리기를 막는 것)

| 줄 | 막는 것 | 근거 |
|---|---|---|
| P1 | Django 4.0 → 6: `requirements/base.txt`가 `Django>=4.0,<4.1`로 묶었고, Wagtail 8.1.1은 `Django>=5.2`를 요구한다. 5.x와 6은 4.0과 호환되지 않아 한 번에 올려야 한다 | `requirements/base.txt:1` · PyPI wagtail 8.1.1 `requires_dist` |
| P2 | Wagtail 2.16 → 8.1: `wagtail>=2.16,<2.17`. 8.1.1은 Python 3.11 이상만 지원 → 지금 Python 3.10.22로는 설치 불가 | `requirements/base.txt:3` · `requires_python >=3.11` |
| P3 | `wagtailfontawesome>=1.1.3,<1.2`(lock: 1.1.4): 2022년 판 지원 범위에 묶여 있다. Wagtail 8.1에서 쓸 수 있는 판이 따로 있는지 확인해야 한다(**추측**: 대응 판이 없거나 `wagtail-font-awesome-svg` 등으로 바꿔야 할 수 있다) | `requirements/base.txt:4` · `settings/base.py:65` · `templates/includes/head.html:30-31` |
| P4 | `django-debug-toolbar>=3.2,<4`: Django 6을 지원하지 않는 판이다(**추측**: 최신판으로 올려야 한다) | `requirements/base.txt:5` · `urls.py:7,23` · `settings/base.py:66,78` |
| P5 | 설치 목록 38개가 2022년 범위로 고정(`django-modelcluster 5.3`, `django-taggit 2.1.0`, `pillow 9.5.0`, `draftjs-exporter 2.1.7`, `willow 1.4.1`, `telepath 0.3.1` 등)이라 Wagtail 8.1이 요구하는 새 범위(`django-modelcluster>=6.5`, `django-taggit>=5`, `draftjs_exporter>=7.3`, `Willow>=1.11`, `telepath>=0.3.1`, `laces`, `django-tasks`, `modelsearch` 등)와 맞지 않는다. 하나씩 올릴 수 없고 새 가상환경에 한 번에 깔아야 한다 | `setup/lock-2022.txt` · PyPI wagtail 8.1.1 `requires_dist` |
| P6 | Pillow 9.5.0은 Python 3.12용 설치 파일이 없다 | 교안 1부 · `setup/lock-2022.txt:pillow==9.5.0` |
| P7 | `setuptools==81.0.0`이 있어야 원본 서버가 뜬다(2022년 패키지가 `pkg_resources`에 기댄다) — 새 판에서는 필요 없을 것이다(**추측**) | `setup/lock-2022.txt:3` |
| P8 | `requirements/production.txt`는 Python 3.12 · Django 6과 맞지 않는 오래된 고정(`elasticsearch==5.5.3`, `psycopg2>=2.7,<3`, `uwsgi`, `whitenoise>=5,<5.1`, `boto3==1.9`, `django-storages<1.9`, `dj-database-url==0.4.1`)을 가진다. 이 챌린지의 범위(유저 화면 · API)는 아니다 | `requirements/production.txt` |

## 2. 코드(import · API가 없어진 것)

| 줄 | 막는 것 | 근거 |
|---|---|---|
| C1 | `wagtail.core.*` 경로가 `wagtail.*`로 바뀌었다(Wagtail 3.0에서 옛 경로 제거). `wagtail.core.models` · `wagtail.core.fields` · `wagtail.core.blocks` · `wagtail.core.urls` 모두 | `base/models.py:16-17` · `blog/models.py:14-15` · `breads/models.py:10-11` · `locations/models.py:9,11` · `base/blocks.py:3` · `search/views.py:5` · `urls.py:9` · `base/templatetags/navigation_tags.py:3` · `management/commands/load_initial_data.py:8` · `settings/base.py:60` |
| C2 | `wagtail.admin.edit_handlers`가 `wagtail.admin.panels`로 바뀌었고, `StreamFieldPanel` · `SnippetChooserPanel` · `ImageChooserPanel`은 없어졌다(`FieldPanel`로 통합) | `base/models.py:8` · `blog/models.py:13,18` · `breads/models.py:7` · `locations/models.py:10` |
| C3 | `StreamField(...)`가 블록 목록을 인자로 받는 옛 형식이다. 새 판은 `use_json_field`를 거쳐 JSON 저장이 기본이고, 블록 선언 방식도 바뀌었다(**추측**: 마이그레이션이 필요하다). 모델 7곳 | `base/models.py:124,174,306,350` · `blog/models.py:70` · `breads/models.py:101` · `locations/models.py:142` |
| C4 | `wagtail.contrib.modeladmin`은 Wagtail 6에서 빠져 별도 패키지(`wagtail-modeladmin`)가 되었다. 지금 `wagtail_hooks.py`의 `ModelAdmin`과 `INSTALLED_APPS`에 있다. 관리 화면은 범위 밖이지만 앱 로딩 자체가 실패할 수 있다 | `base/wagtail_hooks.py:1-72` · `settings/base.py:57` |
| C5 | `wagtail.contrib.search_promotions`(`INSTALLED_APPS`)와 `wagtail.search.models.Query`(`search/views.py`): 검색 화면이 `Query.get(...)`로 인기 검색어를 센다. 이 API가 바뀌었는지 확인해야 한다(**추측**) | `settings/base.py:44` · `search/views.py:6` |
| C6 | `INSTALLED_APPS`의 `'wagtail.core'` 앱 라벨이 `'wagtail'`로 바뀌었다 | `settings/base.py:60` |
| C7 | `wagtail.contrib.simple_translation` · `wagtail.locales` · `wagtail.contrib.redirects`: 앱 이름은 유지되는지 확인해야 한다(**추측**) | `settings/base.py:46,56,59` |
| C8 | `DEFAULT_AUTO_FIELD = "django.db.models.AutoField"`: 새 판에서도 동작은 하지만 마이그레이션 상태와 맞춰야 한다(**추측**) | `settings/base.py:91` |
| C9 | 데이터 주입 명령 `load_initial_data`가 `wagtail.core.models`를 가져온다. 테스트 DB에 예제 데이터를 넣는 길이라 같이 올려야 한다 | `base/management/commands/load_initial_data.py:8` |
| C10 | Django 6에서 없어진 API(`ugettext`, `force_text`, `django.conf.urls.url` 등)를 앱 코드에서 찾아봤으나 **없었다**. 템플릿의 `{% load staticfiles %}`도 없었다 | `grep` 결과 0건 |

## 3. 템플릿 · 프런트(지원이 끝난 것)

| 줄 | 막는 것 | 근거 |
|---|---|---|
| F1 | jQuery 1.12.4 · bootstrap.js 3.3.7을 불러온다. ☰ 메뉴 접기(`navbar-toggle` + `data-toggle="collapse"`)가 이 둘에 기댄다 | `templates/base.html:42-43` · `templates/includes/header.html:8` · `static/js/` |
| F2 | IE8용 `html5shiv` · `respond`를 불러온다 | `templates/includes/head.html:46-47` |
| F3 | Bootstrap 3.3.7 CSS · glyphicons 글꼴을 쓴다 | `templates/includes/head.html:27` · `static/fonts/glyphicons-halflings-regular.*` |
| F4 | FontAwesome 글꼴 아이콘을 `wagtailfontawesome`의 `{% fontawesome_css %}`로 불러온다(P3과 같은 패키지) | `templates/includes/head.html:30-31` |
| F5 | 드롭다운 메뉴가 `data-toggle="dropdown"` + `caret-custom`에 기댄다 | `templates/tags/top_menu.html:7` |

## 4. 데이터

| 줄 | 위험 | 근거 |
|---|---|---|
| D1 | 마이그레이션: Wagtail 2.16 → 8.1 사이의 마이그레이션이 한꺼번에 돈다(StreamField JSON 변환, 페이지 모델 변경 등). 실제 DB는 올리기 전에 복사해 두어야 한다 | `bakerydemodb`(작업본 DB) · 교안 4부 |
| D2 | 검색 색인: DB 검색 백엔드(`wagtail.search.backends.database`)로 설정돼 있어, 올린 뒤 색인을 다시 만들어야 검색이 같은 결과를 낸다(**추측**) | `settings/base.py:181` |
| D3 | 페이지 31개 · 이미지 37개 · 문의 1건 · 이미지 파일(`media/`)이 그대로 남아야 한다 | `notes/keep.md` 「데이터」 |

## 5. 지킬 기능별 위험(`notes/keep.md`의 줄마다)

| 기능 | 위험 | 근거 줄 |
|---|---|---|
| 메뉴 | ☰ 접기가 jQuery/bootstrap.js에 기댄다. 올리며 JS를 바꾸면 깨질 수 있다. 모든 화면의 `base.html`을 쓰므로 가장 넓다 | F1 · F5 |
| 블로그 목록 · 태그 | `RoutablePageMixin`의 `@route`, `ClusterTaggableManager`, `django-taggit` · `modelcluster` 새 판 | C1 · P5 · `blog/models.py:12` |
| 빵 | 원산지 · 종류가 `ParentalManyToManyField` / snippet 모델이다(`@register_snippet`). 패널 import가 바뀐다 | C2 · `breads/models.py:7,19-66` |
| 매장 | 영업시간(`OperatingHours`)과 `is_open`이 현재 시각에 기댄다. 시각을 고정하지 않으면 테스트가 불안정하다 | `locations/models.py:21,180-201` |
| 검색 | `Query`와 검색 색인 API · 색인 재생성 | C5 · D2 · `search/views.py` |
| 문의 | `AbstractEmailForm` · `AbstractFormField`(`wagtail.contrib.forms`) 변경, 폼 제출 저장 | `base/models.py:18` |
| 외부 연동 API | `wagtail.api.v2` 경로 · 필드 · `html_url` · 응답 형식 변화(**추측**: 8.x에서 API 응답 키가 늘거나 바뀔 수 있다) | `api.py` · `urls.py:19` |
| 데이터 | D1 · D3 | — |
| 갤러리 · 소개 · 사이트맵 · 404(더한 기능) | StreamField 본문(C3), 이미지 렌디션(`Pillow`·`Willow` 새 판), 사이트맵 앱 | C3 · P5 · `urls.py:17` |

## 6. 올리지 않을 것

- `requirements/production.txt`(P8): 운영 배포용 고정이다. 이 챌린지는 유저 화면과 API만 다룬다.
- 관리 화면(`/admin/`) 동작 자체: 범위 밖이다. 다만 C4처럼 앱 로딩이 막히면 고친다.
