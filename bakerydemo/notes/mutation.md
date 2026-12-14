# 일부러 깨 보기 — 기능 중심 테스트가 버그를 잡는가

원본(`.venv`: Python 3.10.22 · Wagtail 2.16.3 · Django 4.0.10)에서 `manage.py test`가 17개 모두 통과한 상태에서, keep.md의 기능마다 그 결과를 만드는 앱 코드에 버그를 **하나씩** 넣고 테스트를 돌렸다. 한 번 돌린 뒤 `git restore`로 되돌렸고, 끝난 뒤 `git status`에 앱 파일 변경이 없다(`?? tests/`만).
방법: 임시 스크립트(저장소 밖)가 문자열을 바꿔 테스트를 돌리고 되돌렸다. 넣은 버그 22개 중 22개를 잡았다.

| 기능 | 넣은 버그 | 결과 | 잡은 테스트 |
|---|---|---|---|
| 메뉴(☰) | `header.html` ☰ 단추 이름 `Mobile menu` → `Menu` | FAIL(잡았다) | test_menu_toggle_and_items |
| 메뉴(☰) | `header.html` 메뉴 `id="main-navigation"` → `main-nav` | FAIL | test_menu_toggle_and_items |
| 메뉴 | `navigation_tags.py` 위 메뉴를 3개로 자름 | FAIL | test_menu_toggle_and_items |
| 메뉴(홈) | `home_page.html` 제목 `<h1>`을 비움 | FAIL | test_menu_home_and_pages |
| 블로그 목록 | `blog/models.py` 정렬 `-date_published` → `date_published` | FAIL | test_blog_list_order_and_tags |
| 블로그 태그 | 태그 필터 `posts.filter(tags=tag)` 제거 | FAIL | test_blog_tag_filters |
| 원본의 버그 | `?tag=`가 필터되게 고침(원본 버그를 「고침」) | FAIL | test_blog_query_string_tag_is_ignored |
| 빵 | 목록의 원산지(`bread.origin`)를 숨김 | FAIL | test_breads_origin_and_type |
| 빵 | 상세의 종류(`page.bread_type`)를 숨김 | FAIL | test_breads_origin_and_type |
| 매장 | 목록 정렬 `title` → `-title` | FAIL | test_locations_list |
| 매장 | `is_open`이 늘 False | FAIL | test_location_status_and_hours |
| 매장 | 영업 중 문구를 바꿈 | FAIL | test_location_status_and_hours |
| 검색 | 결과에서 매장을 뺌 | FAIL | test_search_results |
| 검색 | 결과에서 블로그를 뺌 | FAIL | test_search_results |
| 문의 | 감사 화면의 본문을 비움 | FAIL | test_contact_form_and_thanks |
| 외부 연동 API | `pages` 엔드포인트 이름을 바꿈 | FAIL | (setUpClass에서 실패 — 화면을 모으다 멈춤) |
| 외부 연동 API | `images` 엔드포인트 제거 | FAIL | (setUpClass에서 실패) |
| 데이터 | fixture의 이미지 1개 pk를 바꿈(사라진 것처럼) | FAIL | (setUpClass에서 실패 — 이미지 총수가 달라져 연쇄 실패) |
| 갤러리 | `gallery_page.html`의 갤러리 태그를 뺌 | FAIL | test_gallery |
| 소개 | `standard_page.html` 본문을 비움 | FAIL | test_about |
| 사이트맵 | `urls.py`에서 사이트맵 제거 | FAIL | test_sitemap |
| 오류 화면 | `404.html` 제목을 바꿈 | FAIL | test_error_404 |

PASS(놓친 것)는 없다. 처음에 갤러리에 넣은 버그는 템플릿 주석 한 줄이라 실제 동작이 안 바뀌어 PASS였고, 진짜 버그(갤러리 태그 제거)로 바꿔 다시 확인했다.

## 알려 둘 점

- API · 데이터 버그 셋은 `setUpClass`(화면을 한꺼번에 모으는 곳)에서 실패해 어느 테스트가 잡았는지 개별로는 가리지 못한다. 기능을 잡는 것은 맞지만 새 판에서 실패하면 첫 오류가 `setUpClass`로 보일 수 있다. 4부 올리기에서 이런 모습이 나오면 원인은 해당 엔드포인트 쪽이다.
- 마이그레이션 · 패키지 판 · 지원 중단 경고(`-Wa`)는 이 테스트로 지키지 않는다(완료 기준의 별도 명령으로 확인한다).
- ☰ 단추의 실제 접힘 동작(JS)은 브라우저 동작이라 테스트하지 못하고, 단추와 메뉴 마크업까지만 지킨다. 새 판에서는 브라우저로 직접 한 번 본다.

---

## 2차 — 기능 ID 46개 기준으로 재구성한 테스트(2026-12-14)

`docs/FEATURE_CHECKLIST.md`의 기능 ID로 테스트를 다시 짠 뒤(51개: 기능 47 + ID 검사 4) 새 가상환경(`.venv312`)에서 버그를 하나씩 넣고 돌렸다. 한 번 돌린 뒤 `git restore`로 되돌렸고, 끝난 뒤 `git status`에 앱 파일 변경이 없다. **넣은 버그 38개 중 38개를 잡았다.**

| 구분 | 버그 | 잡은 테스트 |
|---|---|---|
| 1차에서 이어 쓴 22개 | 메뉴 · 블로그 · 빵 · 매장 · 검색 · 문의 · API · 데이터 · 갤러리 · 소개 · 사이트맵 · 404 | 기능 ID별 테스트 (예: `blog-order-reversed` → `test_blog_001_list_order_and_tags`) |
| F-NAV-003 | 머리글 검색 폼의 보낼 곳을 바꿈 | `test_nav_003_header_search_form` |
| F-NAV-006 | 푸터 문구를 비움 | `test_nav_006_footer_text` |
| F-NAV-007 | 브레드크럼 클래스를 바꿈 | `test_nav_007_breadcrumbs` |
| F-PAGE-002 | 홈 추천 섹션 제목을 비움 | `test_page_001_home_title_and_cta`(원본 비교로 걸림) |
| F-BLOG-004 | 없는 태그가 블로그 목록으로 되돌아가지 않음 | `test_blog_004_missing_tag_redirects` |
| F-BLOG-005 | 글 상세의 저자를 숨김 | `test_blog_005_detail` |
| F-BREAD-002 / 004 | 쪽 나눔 제거 · 카드 링크를 `#`으로 | `test_bread_002_pagination` · `test_bread_004_card_links` |
| F-LOCATION-002 | 개점 · 마감 정각 경계(`lte` → `lt`, `gte` → `gt`) | `test_location_002_open_status`(경계 시각 행) |
| F-LOCATION-003 / 005 | Closed 표기 변경 · 위도 · 경도 바꿔 읽기 | `test_location_003_hours_table` · `test_location_005_map_values` |
| F-SEARCH-003 / 005 | 빈 검색어 문구 변경 · 검색어 기록 생략 | `test_search_003_empty_query` · `test_search_005_hit_recorded` |
| F-SEARCH-001 · INT | 비공개 글이 검색에 걸림(필터 두 군데 제거) | `test_blog_001_int_unpublished_page_everywhere` |
| F-API-002 | `limit` 상한을 50으로 올림 | `test_api_002_paging_and_limit` |

### 알려 둘 점

- **동등 변이(효과 없는 변경):** 처음에는 검색의 `BlogPage.objects.live()` 한 군데만 뺐는데 테스트가 PASS였다. 아래 `Page.objects.live().filter(...)`가 한 번 더 거르므로 동작이 달라지지 않는 변경이었다. 두 군데를 함께 바꾼 버그로 고쳐 다시 확인했고 잡았다. 한 겹 방어(이중 필터)가 있어 단일 변경은 테스트로 잡을 수 없다.
- **느슨한 연결 하나:** F-PAGE-002(홈 추천 섹션)의 전용 테스트 `test_page_002_home_featured_breads`는 섹션 제목 줄을 지운 버그를 직접 잡지 못하고, 홈 전체를 원본과 견주는 `test_page_001_…`이 잡았다. 제목 글자가 홈의 다른 곳에도 나오기 때문이다(추측). 필요하면 제목 줄을 더 좁게 확인하는 행을 더한다.
- API · 데이터 버그 셋은 1차처럼 `setUpClass`에서 실패해 개별 테스트로 가리지 못한다.
- ☰ 메뉴의 열림(JS)과 지도 표시는 브라우저 동작이라 마크업 · 값까지만 지킨다.
