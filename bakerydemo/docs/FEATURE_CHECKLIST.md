# 기능 중심 체크리스트 — bakerydemo(2022 원본이 지금 하는 일)

이 문서는 **설계만** 한다. 테스트 코드 · 테스트 데이터 · 앱 코드는 만들지도 고치지도 않았다(`docs/TEST_STANDARD.md`와 `tests/`가 이 문서를 받아 확장한다).

## 0. 읽는 법

- **기준:** 「옳은 동작」이 아니라 2022년 원본(태그 `legacy-start`, 원본 `.venv`)이 실제로 내는 결과다. 값은 원본 서버와 같은 예제 데이터(fixture)에서 읽었다. 코드를 직접 열어 읽은 곳은 파일:줄을 달았고, 실행하지 않고 읽기만 한 것은 「추측」이라고 썼다.
- **범위:** 유저가 쓰는 화면과 외부 연동 API(`/api/v2/…`). 관리 화면(`/admin/`)과 운영 배포는 범위 밖이다.
- **ID:** `F-{DOMAIN}-{NNN}`(CLAUDE.md 「ID 컨벤션」). 도메인은 `NAV · PAGE · BLOG · BREAD · LOCATION · SEARCH · CONTACT · API · DATA`.
- **역할:** 이 사이트의 역할은 둘이다. 「방문자」(로그인 없음, 모든 화면과 문의 폼) · 「외부 시스템」(API 읽기). 권한이 갈리는 기능은 없다(방문자는 읽기 전용 + 문의 쓰기). 관리자(`/admin/`)는 범위 밖.
- **표시:** ⚠ = 원본의 버그나 특이 동작(지킨다, 표시만 한다) · ❓ = 아직 확인하지 못함(추측) · ⏱ = 지금 시각에 따라 결과가 달라진다(시각을 고정해 확인).
- **「기존」 칸:** 이미 있는 테스트(`tests/test_features.py` 17개)가 이 기능을 지키는지. 「없음」은 4부에서 채울 빈 곳이다.

## 1. 공통 데이터 구축 흐름

기능마다 데이터 구축은 다음 네 단계다. 아래 기능 표의 「데이터」 칸은 이 흐름의 어느 단계에서 무엇을 쓰는지를 적는다.

| 단계 | 하는 일 | 지금 쓰는 도구 |
|---|---|---|
| ① 초기 상태 설정 | 빈 테스트 DB에 마이그레이션을 적용하고, 사이트 기본 페이지(「Welcome to your new Wagtail site!」)와 기본 Site를 지운다 | `tests/helpers.py`의 `load_example_data()`(앞 절반) |
| ② 사전 데이터 생성 | 예제 데이터 fixture를 올리고 검색 색인을 만든다(페이지 31 · 이미지 37 · 문의 1 · 빵 11 · 블로그 6 · 매장 6 · 영업시간 42 · 사람 4 · 태그 13) | `loaddata bakerydemo.json` + `update_index` |
| ③ 입력 데이터 구성 | 요청 주소 · 쿼리 · POST 본문 · 고정할 시각(`OPEN_NOW` · `CLOSED_NOW`) | `tests/helpers.py`의 상수와 Parameterized 행 |
| ④ 기대 결과 정의 | 원본이 낸 출력(`tests/expected/*.json`)과 체크리스트에 적은 값 | `tests/capture_expected.py`(한 번) |

재사용: ①②는 모든 기능이 같은 데이터를 공유하므로 클래스당 한 번(`setUpTestData`)만 한다. 새 데이터가 필요한 기능(예: 빈 매장 · 페이지 나눔 경계)은 Factory(`tests/factories.py`, 4부에서 만든다)로 필요한 만큼만 더한다.
의존: 블로그 태그 · 검색 · API는 ②의 색인과 태그 데이터에 기댄다. 매장 영업 상태는 ③의 시각 고정에 기댄다.

## 2. 기능 목록

### NAV — 메뉴 · 머리글 · 푸터 · 오류 · 사이트맵

| ID | 기능(사용자 관점) | 목적 | 사전 조건 | 입력 · 행동 | 기대 결과 | 데이터 | 커버리지(정상 · 경계 · 비정상) | 연계 · 비고 | 기존 |
|---|---|---|---|---|---|---|---|---|---|
| F-NAV-001 | 위 메뉴로 각 화면에 간다 | 모든 화면의 길잡이 | 사이트 루트 아래에 메뉴 표시 페이지 6개 | 아무 화면에서 메뉴 항목을 누른다 | Breads(`/breads/`) · Locations · Blog · Gallery · Contact Us · About 순서, 각 응답 200 | ②의 페이지 트리 | 정상: 항목 6개 이동. 경계: 메뉴 표시를 끈 페이지는 항목에 없음(❓) | `navigation_tags.py:top_menu`가 `in_menu()`로 거른다(`notes/gap.md` C1) | 있음 |
| F-NAV-002 | 좁은 화면에서 ☰ 단추를 누르면 메뉴가 열린다 | 모바일 길잡이 | 폭 좁음 | ☰(`Mobile menu`)를 누른다 | `#main-navigation`이 열려 메뉴 항목 6개가 보인다 | — | 마크업(단추 이름 · 대상 id · 항목)은 테스트 가능. 열림 동작은 jQuery 1.12 + bootstrap.js 3.3.7이라 브라우저 확인 필요 | gap.md F1 · F5. 2026-12-14 브라우저로 한 번 확인함(`notes/report.md`) | 일부(마크업) |
| F-NAV-003 | 머리글의 검색 칸에서 검색어를 보낸다 | 어느 화면에서나 검색 | — | `q`에 글자를 넣고 보낸다 | `/search`로 `q=글자`가 전달된다 | — | 정상: 입력 있음. 비정상: 빈 입력 → F-SEARCH-003 | form `action="/search"`(끝 슬래시 없음, `header.html`) ⚠ 슬래시 없이 보내므로 리다이렉트가 한 번 든다(❓) | 없음 |
| F-NAV-004 | 없는 주소는 「Page not found」 404 화면이 뜬다 | 오류 안내 | — | `/zzz/` · `/breadz/` · `/breads/zzz/` | 응답 404, 제목 「Page not found」 「Sorry, this page could not be found.」 | — | 정상: 없는 주소 3종 | `404.html` | 있음(`error_404`) |
| F-NAV-005 | `/sitemap.xml`이 사이트의 페이지를 알려 준다 | 검색 엔진용 | 공개 페이지 | `/sitemap.xml` | 응답 200, 항목 30개(홈 포함) | ②의 31 페이지 − 루트 | 경계: 항목 수(30) | ⚠ 주소의 호스트는 사이트 설정 값(`127.0.0.1:8000`) | 있음 |
| F-NAV-006 | 푸터에 저작권 문구와 소셜 아이콘 링크가 보인다 | 사이트 소개 | `FooterText` 스니펫 1건 | 아무 화면 아래 | 「Copyright The Wagtail Bakery, 2019. All rights reserved.」와 인용문, FontAwesome 아이콘(GitHub · Twitter · 링크) | ②의 `base_footertext` 1건 | 정상 1건. 비정상: 푸터 텍스트 없음 → 푸터 블록 생략(❓) | `footer.html`, `head.html`의 FA CSS(gap.md F4, decisions.md 2번) | 없음 |
| F-NAV-007 | 화면 위에 현재 위치(브레드크럼) 길잡이가 있다 | 위치 안내 | 홈이 아닌 페이지 | 하위 페이지를 연다 | `breadcrumb` 내비게이션이 있다(항목 글은 ❓) | — | 정상: 블로그 글 · 빵 · 매장 상세 | `breadcrumbs.html` | 없음 |

### PAGE — 홈 · 소개 · 갤러리

| ID | 기능 | 목적 | 사전 조건 | 입력 · 행동 | 기대 결과 | 데이터 | 커버리지 | 연계 · 비고 | 기존 |
|---|---|---|---|---|---|---|---|---|---|
| F-PAGE-001 | 홈에 제목과 소개 문구, 「Learn more about Wagtail」 링크가 보인다 | 첫인상 | 홈 페이지 | `/` | 「Welcome to the Wagtail Bakery!」 · 「A sample site designed to demonstrate the capabilities of the Wagtail Content Management System.」 · 링크 `/about/` | HomePage 1건 | 정상 | 히어로 이미지는 렌디션(Willow · Pillow 새 판, gap.md P5) | 있음(제목만) |
| F-PAGE-002 | 홈에 「Our most excellent bread」 추천 섹션이 빵 미리보기 4개를 보인다 | 빵 소개 | `featured_section_1` 등이 빵 목록 페이지를 가리킴 | `/` | 섹션 제목 「Our most excellent bread」 · 소개문 · 「Breads」 링크 · Anadama · Anpan · Appam · Arepa 4개 링크(`/breads/<slug>/`) | HomePage의 featured 필드 | 경계: 미리보기 개수 4. 비정상: 섹션 페이지 연결 없음(❓) | ⚠ 추천 섹션 제목 글은 데이터(`featured_section_1_title`)에서 온다 | 없음 |
| F-PAGE-003 | 홈의 본문(StreamField)이 글 · 링크로 보인다 | 소개 본문 | HomePage.body | `/` | 「Bread is a staple food … agriculture. …」 문단과 위키백과 링크(staple food · dough · flour · water · baking · agriculture) | StreamField JSON | 정상 1건 | 본문 저장 방식이 마이그레이션으로 바뀜(gap.md C3) | 없음 |
| F-PAGE-004 | 소개(`/about/`)에 제목과 본문이 보인다 | 사이트 안내 | StandardPage | `/about/` | 「About」 · 「Welcome to the Wagtail Demo Site!」 · 목록 항목 · 링크(StreamFields · tutorial) | StandardPage 1건 | 정상 | — | 있음 |
| F-PAGE-005 | 갤러리(`/gallery/`)에 이미지와 캡션이 보인다 | 이미지 모음 | GalleryPage + 컬렉션 | `/gallery/` | 이미지 11개와 캡션(Breads 1~6 · Yeast · Bedouins · Ølandshvedebrød · Soda Bread · Sandwich Bread) | 컬렉션의 이미지 | 경계: 이미지 수 11. 비정상: 컬렉션에 이미지 없음(❓) | `gallery_tags.py`(Image 조회), 렌디션 | 있음 |

### BLOG — 블로그

| ID | 기능 | 목적 | 사전 조건 | 입력 · 행동 | 기대 결과 | 데이터 | 커버리지 | 연계 · 비고 | 기존 |
|---|---|---|---|---|---|---|---|---|---|
| F-BLOG-001 | 블로그 목록(`/blog/`)에 글이 최신순으로 제목 · 요약 · 날짜 · 저자와 함께 나온다 | 글 탐색 | BlogPage 6건 | `/blog/` | 「The Great Icelandic Baking Show」(March 21, 2019) · Desserts with Benefits(Feb. 24) · Bread and Circuses(Feb. 14) · The Joy of (Baking) Soda(Feb. 8) · The Greatest Thing Since Sliced Bread(Feb. 2) · Tracking Wild Yeast(Jan. 12) 순, 저자가 둘이면 「Lightnin' Hopkins, Roberta Johnson」처럼 쉼표로 | ②의 6건 + 저자 관계 | 정상: 6건. 경계: 날짜가 같은 글의 순서(❓). 비정상: 글이 0건(❓) | `BlogIndexPage.get_context` 정렬 `-date_published`(`blog/models.py:172`) | 있음 |
| F-BLOG-002 | 블로그 위쪽 태그 단추를 누르면 그 태그의 글만 남는다 | 태그 탐색 | 태그 8개가 붙은 글 | `/blog/tags/<태그>/` | 「Viewing all blog posts by <태그>」 + 그 태그의 글만(yeast 3건 · baking 1건 · fire 1건) | 태그 13개 중 글에 붙은 8개 | 정상: 3 · 1 · 1건. 경계: 글이 정확히 1건인 태그 | `@route('^tags/([\w-]+)/$')`(`blog/models.py:182`) | 있음 |
| F-BLOG-003 | ⚠ 쿼리 문자열 태그(`/blog/?tag=yeast`)는 무시되고 전체 글이 나온다 | 원본 특성 | — | `/blog/?tag=yeast` | 전체 6건(`/blog/`와 같은 글) | — | 정상 1종 | 새 판에서 우연히 필터되면 달라진 것(decisions에 적는다) | 있음 |
| F-BLOG-004 | 없는 태그(`/blog/tags/zzz/`)나 태그 목록(`/blog/tags/`)은 블로그 목록으로 되돌아간다 | 잘못된 태그 처리 | — | 없는 태그 주소 | 응답 302(블로그 목록으로) | — | 비정상: 없는 태그 · 태그 없는 경로 | ⚠ 404가 아니라 리다이렉트(`tag_archive` 안의 처리, 코드 읽기 ❓) | 없음 |
| F-BLOG-005 | 글 상세에 제목 · 소제목 · 본문 · 저자 · 날짜 · 태그 링크가 보인다 | 글 읽기 | BlogPage | `/blog/wild-yeast/` | 「Tracking Wild Yeast」 · 「The art of cultivating yeast」 · 본문 · 「Roberta Johnson」 · 「Jan. 12, 2019」 · 태그 링크 `/blog/tags/yeast` · `/blog/tags/fermentation` | 글 1건 + 저자 + 태그 | 정상 1건. ⚠ 태그 링크에 끝 슬래시가 없다 | `blog_page.html`, `get_tags`(`blog/models.py:110`) | 없음 |

### BREAD — 빵

| ID | 기능 | 목적 | 사전 조건 | 입력 · 행동 | 기대 결과 | 데이터 | 커버리지 | 연계 · 비고 | 기존 |
|---|---|---|---|---|---|---|---|---|---|
| F-BREAD-001 | 빵 목록(`/breads/`)에 빵마다 이름 · 원산지(Origin) · 종류(Type)가 보인다 | 빵 탐색 | BreadPage 11건 | `/breads/` | Bolani(Afghanistan · Flatbread) · Black bread(Scandinavia · Rye bread) · Bhakri(India Pakistan · Unleavened Flatbread) · Appam(India (Kerala) Sri Lanka · Varies widely) · Arepa(South America (Northern) · Cornbread) … 11건 | ②의 11건 + 나라 · 종류 | 정상: 11건. 경계: 원산지 2개인 빵(Bhakri · Appam) · 원산지 이름에 기호(Polish/Ashkenazi Jewish) | 목록 정렬은 최신 게시 순이다(❓ 코드 읽기 필요, 출력 순서는 기대값에 고정) | 있음 |
| F-BREAD-002 | 빵이 많으면 쪽으로 나뉘어 「previous · 1 (current) · next」가 보인다 | 목록 나눔 | 한 쪽 12건 미만 | `/breads/`, `/breads/?page=2` | 11건이라 한 쪽에 모두. `?page=2`도 같은 화면(마지막 쪽으로 되돌림) | 11건 | 경계: 한 쪽 기준(12건 ❓)의 직전. ⚠ 쪽 번호 초과는 오류 없이 처음/마지막 쪽 | `breads_index_page.html` · `pagination.html` | 일부 |
| F-BREAD-003 | 빵 상세에 소개글 · 원산지 · 종류가 보인다 | 빵 읽기 | BreadPage | `/breads/bolani/` · `/breads/anadama-bread/` | 「Origin Afghanistan Type Flatbread」 · 소개 문단 / 「Anadama … Origin United States (New England) Type Yeast bread」 | 빵 1건 | 정상 2건. 비정상: 원산지 없음(❓) | `bread_page.html:32-41`(`{% if page.origin %}`) | 있음(Bolani) |
| F-BREAD-004 | 빵 목록의 카드를 누르면 그 빵 상세로 간다 | 이동 | — | 카드를 누른다 | 링크 `/breads/<slug>/`(예: `/breads/baguette-french-stick-french-bread/`) | 슬러그 | 정상: 슬러그가 이름과 다른 빵(Baguette · Appam) | — | 일부(링크는 기대값에) |

### LOCATION — 매장

| ID | 기능 | 목적 | 사전 조건 | 입력 · 행동 | 기대 결과 | 데이터 | 커버리지 | 연계 · 비고 | 기존 |
|---|---|---|---|---|---|---|---|---|---|
| F-LOCATION-001 | 매장 목록(`/locations/`)에 매장 6곳이 이름순으로 주소 · 「Map」 링크와 함께 보인다 | 매장 탐색 | LocationPage 6건 | `/locations/` | Akranes · Hof · Höfn · Reykjavik · Selfoss · Vik 순, 주소 줄바꿈(`Skagabraut 43, 300 Akranes, Iceland` 등), Map 6개 | 6건 | 정상. 경계: 이름에 비ASCII(Höfn · Reykjavík 주소) | `locations_index_page` 정렬 `title`(`locations/models.py:120`) | 있음 |
| F-LOCATION-002 | ⏱ 매장 상세에 지금 영업 중이면 「This location is currently open」, 아니면 「Sorry, this location is currently closed」가 보인다 | 영업 상태 | 요일별 영업시간 | 매장 상세를 시각별로 연다 | Reykjavik 수요일 10:00 → open 문구, 수요일 03:00 → closed 문구 | `OPEN_NOW` · `CLOSED_NOW` 고정 시각 | 정상: 영업 중 · 영업 전. 경계: 개점 정각 · 마감 정각(`opening_time__lte` · `closing_time__gte`, ❓) · 휴무 요일 · 시각 칸이 비어 있는 날(❓) | ⚠ `is_open`은 서버의 naive 시각을 쓴다(`locations/models.py:185`). 시각 고정은 `bakerydemo.locations.models.datetime` 패치 | 있음 |
| F-LOCATION-003 | 매장 상세에 요일별 영업시간 표가 보인다 | 영업시간 안내 | `LocationOperatingHours` 매장당 7건 | `/locations/hofn/` 등 | 월~일 한 줄씩 `MON : 9 a.m. - 6 p.m.` … `SUN : Closed`, 정오는 `noon`(London 일요일 `9 a.m. - noon`) | 영업시간 42건 | 정상. 경계: Closed · noon 표기 | `location_page.html:41-51` | 있음(Reykjavik 일부) |
| F-LOCATION-004 | 매장 상세에 주소 · 소개 본문이 보인다 | 매장 안내 | LocationPage | `/locations/hofn/` | 「Address Hafnarbraut, 780 Höfn í Hornafirði, Iceland」 · 본문(StreamField) · 「Now with sugar」 같은 소제목 | 매장 1건 | 정상 | 본문은 gap.md C3 | 없음 |
| F-LOCATION-005 | 매장 상세에 위도 · 경도로 지도가 연결된다 | 위치 안내 | `lat_long` 값 | 매장 상세 | 지도 요소가 위도 · 경도 · 지도 키로 그려진다(JS 지도라 브라우저 필요) | `lat_long` | ❓ 위도 · 경도 칸의 형식, Google 지도 키는 데모 키(`settings/base.py:GOOGLE_MAP_API_KEY`) | 테스트는 마크업의 값까지만(추측) | 없음 |

### SEARCH — 검색

| ID | 기능 | 목적 | 사전 조건 | 입력 · 행동 | 기대 결과 | 데이터 | 커버리지 | 연계 · 비고 | 기존 |
|---|---|---|---|---|---|---|---|---|---|
| F-SEARCH-001 | 검색하면 맞는 빵 · 블로그 글 · 매장이 종류 표시와 함께 나온다 | 사이트 검색 | 검색 색인(`update_index`) | `/search/?q=<글자>` | `anadama` → 「Bread: Anadama」, `reykjavik` → 「Location: Reykjavik」, `bread` → 빵 + 「Blog post:」 4건(Bagel은 새 판에서 빠짐 — decisions 6번) | 색인 72 객체 | 정상: 글 · 빵 · 매장 각 1종 이상. 경계: 대소문자(❓) · 부분 일치(❓) | `search/views.py`(`database` 백엔드일 때 모델 셋을 따로 검색) | 있음 |
| F-SEARCH-002 | 맞는 것이 없으면 「No results found」가 보인다 | 결과 없음 안내 | — | `q=nonexistentzzz` | 「Search results」 · 「No results found」 | — | 비정상: 무의미한 글자 | — | 있음 |
| F-SEARCH-003 | 검색어가 비면 「You didn’t search for anything!」이 보인다 | 빈 입력 안내 | — | `/search/` · `/search/?q=` | 「Search results」 · 「You didn’t search for anything!」 | — | 누락값: `q` 없음 · `q` 빈 값 | `search_results.html` | 없음 |
| F-SEARCH-004 | 결과가 많으면 10건씩 쪽으로 나뉜다 | 나눔 | 결과 11건 이상 | `q=a&page=2` | 결과가 10건 이하면 한 쪽, 쪽 번호가 범위를 넘으면 마지막 쪽 | — | 경계: 10건 · 11건(❓ 예제 데이터로는 11건 이상 만들기 어려움 — Factory 필요) | `Paginator(search_results, 10)`(`search/views.py`) | 일부 |
| F-SEARCH-005 | 검색하면 검색어와 일별 조회수가 기록된다 | 인기 검색어 | `search_promotions` 앱 | 검색한다 | `Query`에 검색어 1건, `QueryDailyHits`에 오늘 날짜 조회수 1 | — | 정상 1종. ⚠ 읽기 화면이 DB에 쓴다(실제 DB로 검색해 보면 기록이 늘어난다 — decisions 8번) | gap.md C5 · `Query` 이동 | 없음 |

### CONTACT — 문의

| ID | 기능 | 목적 | 사전 조건 | 입력 · 행동 | 기대 결과 | 데이터 | 커버리지 | 연계 · 비고 | 기존 |
|---|---|---|---|---|---|---|---|---|---|
| F-CONTACT-001 | 문의 화면에 폼(Subject · Your Name · Your Email · Purpose(Comment · Question · Feedback) · Body)이 보인다 | 문의 입력 | FormPage + 필드 5개 | `/contact-us/` | 라벨 5개와 Purpose 선택지 3개, 안내문 | `base_formfield` 5건 | 정상 | gap.md 문의 줄 | 있음 |
| F-CONTACT-002 | 필수 칸이 비었거나 이메일 형식이 틀리면 같은 폼이 다시 나오고 저장되지 않는다. ⚠ 오류 문구 「This field is required.」는 빈 폼일 때만 보이고, 일부만 채우거나 이메일이 틀린 폼에는 문구가 없다(원본을 직접 확인함) | 입력 검증 | — | 빈 폼 · 일부만 · `your_email=not-an-email` | 응답 200, 같은 폼, 제출 저장 0건(빈 폼만 오류 문구) | — | 누락값: 빈 폼 · 일부. 비정상: 이메일 형식. 경계: 선택칸(Purpose)만 있음(❓) | — | 일부(빈 폼) |
| F-CONTACT-003 | 문의를 보내면 「Thanks!」 감사 화면이 뜨고 제출이 1건 저장된다 | 문의 접수 | 올바른 입력 | 5개 칸을 채워 보낸다 | 「Contact Us」 · 「Thanks!」 · 「We've received your message and will get back to you shortly.」, `FormSubmission` +1 | 제출 1건 | 정상 1종 | ⚠ 테스트가 실제 DB에 보내면 문의가 늘어 「문의 1건 그대로」가 깨진다 — 테스트 DB에서만 | 있음 |
| F-CONTACT-004 | 문의를 보내면 알림 메일이 1통 만들어진다 | 담당자 알림 | `to_address` · 메일 백엔드 | 정상 제출 | 메일 1통(테스트 백엔드의 `mail.outbox`) | — | ❓ 받는 주소가 비어 있으면 발송하지 않는지(데모 폼의 `to_address` 값) | 이번 확인에서는 1통이 만들어졌다(2026-12-14 직접 확인). 내용은 미확인 | 없음 |

### API — 외부 연동

| ID | 기능 | 목적 | 사전 조건 | 입력 · 행동 | 기대 결과 | 데이터 | 커버리지 | 연계 · 비고 | 기존 |
|---|---|---|---|---|---|---|---|---|---|
| F-API-001 | `/api/v2/pages/`가 페이지 30건의 이름과 값을 JSON으로 준다 | 외부 시스템 연동 | 공개 페이지 | `GET /api/v2/pages/` | `meta.total_count` 30, 항목 키 `id` · `meta` · `title`, 첫 항목 id 60 `base.HomePage` 「Welcome to the Wagtail Bakery!」, `meta`의 키(`detail_url` · `first_published_at` · `html_url` · `locale` · `slug` · `type`) | 페이지 30 | 정상. 경계: 항목 수(20 기본 한도) | ⚠ `html_url`은 사이트 설정 호스트(`127.0.0.1:8000`) | 있음 |
| F-API-002 | 쪽 나눔과 `limit` 제한이 그대로다 | 응답 크기 | — | `?limit=20&offset=20` · `?limit=50` · `?limit=20&offset=40` | 둘째 쪽 10건(첫 id 61), `limit=50`은 400 + `{"message": "limit cannot be higher than 20"}`, offset 범위 밖은 빈 `items` | — | 경계: limit 20 · 21 이상 · offset 범위 밖 | — | 일부 |
| F-API-003 | 페이지 하나(`/api/v2/pages/34/`)의 키와 값이 그대로다 | 상세 조회 | — | `GET /api/v2/pages/34/` | 키 `id` · `meta` · `title`(+`meta.parent` 등), 없는 id(`9999`)는 404 + `{"message": "No Page matches the given query."}` | — | 정상 + 비정상(없는 id) | 8.x에서 응답 키가 늘 수 있다(추측) | 일부 |
| F-API-004 | `/api/v2/pages/?type=blog.BlogPage`처럼 종류로 거른다 | 필터 | — | `?type=blog.BlogPage` | `total_count` 6 | — | 정상 1종. ❓ 다른 type · 없는 type | — | 없음 |
| F-API-005 | `/api/v2/images/`가 이미지 37건의 총수와 항목을 준다 | 이미지 연동 | 이미지 37 | `GET /api/v2/images/` | `total_count` 37 | 이미지 37 | 정상 | 렌디션 · 다운로드 주소 | 있음 |
| F-API-006 | `/api/v2/documents/`가 문서 0건을 준다 | 문서 연동 | 문서 0 | `GET /api/v2/documents/` | `total_count` 0 | — | 경계: 0건 | — | 있음 |

### DATA — 데이터

| ID | 기능 | 목적 | 사전 조건 | 입력 · 행동 | 기대 결과 | 데이터 | 커버리지 | 연계 · 비고 | 기존 |
|---|---|---|---|---|---|---|---|---|---|
| F-DATA-001 | DB의 페이지가 31개(모두 공개)다 | 데이터 보존 | 올리기 전후 | 행 수를 센다 | 31 · 공개 31 | `wagtailcore_page` | 경계: 올리기 전후 같음 | `notes/report.md`의 전후 표 | 있음 |
| F-DATA-002 | 이미지가 37개다 | 데이터 보존 | — | 행 수 | 37 | `wagtailimages_image` | — | 이미지 파일은 `bakerydemo/media/` | 있음 |
| F-DATA-003 | 문의 제출이 1건 남아 있다 | 데이터 보존 | — | 행 수 | 1 | `wagtailforms_formsubmission` | — | F-CONTACT-003이 테스트에서 +1 한다(실제 DB에는 넣지 않는다) | 있음 |
| F-DATA-004 | 앱 데이터가 그대로다(빵 11 · 블로그 6 · 매장 6 · 영업시간 42 · 사람 4 · 태그 13 · 사용자 1) | 데이터 보존 | — | 행 수 | 위 수 | 앱 테이블 | — | 올리기 전후는 `notes/report.md` | 없음 |
| F-DATA-005 | 검색 색인에 객체가 72개 들어 있다(`update_index`) | 검색 정확성 | 색인 재생성 | `update_index` | `indexed 72 objects` | — | ❓ 올린 뒤 색인을 다시 만들지 않으면 검색이 어긋난다 | decisions 8번 · gap.md D2 | 없음 |

## 3. 여러 화면에 걸친 연계 · 정합성

| 연계 | 관계 | 근거 | 표시 |
|---|---|---|---|
| 홈 → 빵 | 홈의 추천 섹션 4개 링크는 F-BREAD-001의 목록과 같은 빵이어야 한다 | `home_page.html`, `featured_section_1` | 확인함(Anadama · Anpan · Appam · Arepa) |
| 검색 → 상세 | F-SEARCH-001의 링크가 F-BLOG/BREAD/LOCATION 상세 주소와 같다(`/blog/...` · `/breads/...`) | `search_results.html` | 확인함 |
| 메뉴 → 화면 | F-NAV-001의 항목이 F-BLOG-001 · F-BREAD-001 · F-LOCATION-001 · F-PAGE-005 · F-CONTACT-001 · F-PAGE-004 화면으로 간다 | `top_menu.html` | 확인함 |
| 문의 → 데이터 | F-CONTACT-003의 제출이 F-DATA-003의 수를 바꾼다(테스트 DB에서) | `FormSubmission` | 확인함 |
| 검색 → 통계 | F-SEARCH-005의 기록이 읽기 화면에서 DB를 바꾼다 | `Query.add_hit` | ⚠ 원본 특성, 실제 DB에서 검색해 보면 늘어난다 |
| 매장 → 시각 | F-LOCATION-002가 서버 시각에 기댄다 → 시각 고정 없이는 결과가 시간에 따라 바뀐다 | `locations/models.py:185` | ⏱ |

## 4. 커버리지 설계 — 입력 종류별

| 종류 | 설계 | 해당 기능 |
|---|---|---|
| 정상값 | 예제 데이터의 대표 값(예: 블로그 글 6건, 빵 11건, 태그 yeast 3건) | 모든 기능 |
| 경계값 | 개수 경계(글이 정확히 1건인 태그, 갤러리 이미지 11, 검색 결과 10 · 11건), 시각 경계(개점 · 마감 정각), 쪽 번호 초과 | F-BLOG-002 · F-LOCATION-002 · F-SEARCH-004 · F-BREAD-002 · F-API-002 |
| 경계 직전 · 직후 | 개점 1분 전 · 개점 정각 · 마감 정각 · 마감 1분 뒤, `limit` 20 · 21, 쪽 11 · 12 | F-LOCATION-002 · F-API-002 · F-BREAD-002 |
| 비정상값 | 없는 주소 · 없는 태그 · 없는 API id · 이메일 형식 | F-NAV-004 · F-BLOG-004 · F-API-003 · F-CONTACT-002 |
| 누락값 | `q` 없음 · 빈 폼 · 일부만 채운 폼 | F-SEARCH-003 · F-CONTACT-002 |
| 권한 · 상태 | 이 사이트의 방문자는 읽기 + 문의 쓰기뿐이다. 비공개(`live=False`) 페이지가 화면 · API · 검색에서 빠지는지는 ❓(예제에는 비공개 페이지가 없어 Factory로 만들어 확인) | F-NAV-005 · F-API-001 · F-SEARCH-001 |

## 5. 선정 근거(예시 두 건)

- **F-LOCATION-002 (영업 상태):** 입력 `수요일 10:00`(영업 시간 안, Reykjavik WED 6 a.m.–6 p.m.) → open 문구, `수요일 03:00`(개점 3시간 전) → closed 문구. 경계(개점 정각 · 마감 정각)는 `lte`/`gte`라 포함인지 Factory로 만든 매장 1곳으로 확인한다. 이유: 원본이 시각에 직접 기대는 유일한 화면이라 시각 고정이 없으면 테스트가 흔들린다.
- **F-API-002 (쪽 나눔):** 입력 `limit=20&offset=20` → 10건, `limit=50` → 400, `offset=40` → 빈 목록. 이유: 외부 시스템이 이 숫자와 오류 문구에 기대고, 새 판에서 응답 키 · 기본 한도가 바뀔 수 있는 곳이다(gap.md 외부 연동 API 줄).

## 6. 최종 검토

- **누락:** 관리 화면(범위 밖), 운영 배포 설정(범위 밖), 로케일(`WAGTAIL_I18N_ENABLED=True`, 언어 3개 en · de · ar)로 다른 언어 화면은 ❓ 확인하지 않았다 — 예제 데이터는 영어 한 가지다.
- **중복:** F-DATA-001~004는 `notes/report.md`의 전후 표와 같은 값이다(문서 중복이 아니라 테스트에서 한 번에 확인하는 묶음).
- **ID 규칙:** 9개 도메인 · 46개 기능(NAV 7 · PAGE 5 · BLOG 5 · BREAD 4 · LOCATION 5 · SEARCH 5 · CONTACT 4 · API 6 · DATA 5)이다. 번호는 도메인 안에서 001부터 이어지고 중복이 없다.
- **확인하지 못한 것(❓):** 위 표의 ❓ 줄. 4부(테스트 구축)와 `docs/FEATURE_MAP.md`가 코드 · 테스트와 이어 줄 때 확인한다.
