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
