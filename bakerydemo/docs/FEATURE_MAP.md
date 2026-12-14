# 기능–코드–테스트 매핑

바뀐 파일에서 다시 돌릴 테스트를 바로 찾는 표다. 한 행 = 기능 하나. 기능 · 코드 · 테스트가 바뀔 때마다 **같은 작업에서 이 파일도 고친다**(CLAUDE.md 「매핑 유지」). 기계가 읽는 형식이라 표의 꼴을 바꾸지 않는다(`harness/select_tests.py` · `tests/test_ids.py`가 읽는다).

## 읽는 법

- **기능 ID**는 `docs/FEATURE_CHECKLIST.md`와 같다. 한 기능은 한 행이다.
- **코드**는 `파일` 또는 `파일:이름`을 ` · `로 잇는다. 경로는 저장소 맨 위(`bakerydemo/`) 기준이다.
- **테스트**는 `테스트 ID → 테스트 이름 · 테스트 이름`을 `;`로 잇는다. 한 테스트 ID가 여러 기능 행에 나오면 그 테스트가 여러 기능을 함께 검증하는 것이다(다대다). 테스트 이름은 `tests/cases/*.py`의 메서드다.
- 영향 범위 선별: 바뀐 파일 → 아래 「공용 코드」이면 전체 → 아니면 그 파일이 적힌 행의 테스트 → 어느 행에도 없으면 전체. 병합 전에는 늘 전체 회귀.

## 공용 코드 (바뀌면 전체 테스트)

모든 화면 · 모든 기능이 실행하는 코드다. 아래 패턴에 맞는 파일이 바뀌면 선별하지 않고 전체를 돌린다.

- `bakerydemo/settings/*`
- `bakerydemo/urls.py`
- `bakerydemo/wsgi.py`
- `bakerydemo/templates/base.html`
- `bakerydemo/templates/includes/*`
- `bakerydemo/templates/blocks/*`
- `bakerydemo/templates/base/include/*`
- `bakerydemo/templates/500.html`
- `bakerydemo/templates/tags/sidebar_menu.html`
- `bakerydemo/templates/tags/table_of_contents_menu.html`
- `bakerydemo/templates/search/search_box.html`
- `bakerydemo/__init__.py`
- `bakerydemo/*/__init__.py`
- `bakerydemo/base/templatetags/__init__.py`
- `bakerydemo/base/wagtail_hooks.py`
- `bakerydemo/locations/choices.py`
- `bakerydemo/static/*`
- `bakerydemo/*/migrations/*`
- `bakerydemo/base/fixtures/*`
- `bakerydemo/base/management/*`
- `requirements/*`
- `manage.py`
- `tests/helpers.py`
- `tests/factories.py`
- `tests/cases/*`
- `tests/expected/*`

## 매핑 표

| 기능 ID | 기능 | 코드 | 테스트 | 비고 |
|---|---|---|---|---|
| F-NAV-001 | 위 메뉴로 각 화면에 간다 | bakerydemo/base/templatetags/navigation_tags.py:top_menu · bakerydemo/templates/tags/top_menu.html · bakerydemo/templates/tags/top_menu_children.html | T-NAV-001-FUNC-001 → test_nav_001_menu_items_and_pages | |
| F-NAV-002 | ☰ 단추가 위 메뉴를 가리킨다 | bakerydemo/templates/includes/header.html | T-NAV-002-FUNC-001 → test_nav_002_mobile_toggle_markup | 열림 동작은 브라우저 확인 |
| F-NAV-003 | 머리글 검색 폼이 /search로 q를 보낸다 | bakerydemo/templates/includes/header.html · bakerydemo/search/views.py | T-NAV-003-FUNC-001 → test_nav_003_header_search_form | |
| F-NAV-004 | 없는 주소는 404 화면이다 | bakerydemo/templates/404.html | T-NAV-004-FUNC-001 → test_nav_004_not_found | |
| F-NAV-005 | 사이트맵이 공개 페이지를 알려 준다 | bakerydemo/urls.py:sitemap | T-NAV-005-FUNC-001 → test_nav_005_sitemap ; T-BLOG-001-INT-001 → test_blog_001_int_unpublished_page_everywhere | |
| F-NAV-006 | 푸터의 저작권 문구와 인용문 | bakerydemo/templates/includes/footer.html · bakerydemo/base/models.py:FooterText · bakerydemo/base/templatetags/navigation_tags.py:get_footer_text | T-NAV-006-FUNC-001 → test_nav_006_footer_text | |
| F-NAV-007 | 하위 페이지에 브레드크럼이 있다 | bakerydemo/templates/tags/breadcrumbs.html · bakerydemo/base/templatetags/navigation_tags.py:breadcrumbs | T-NAV-007-FUNC-001 → test_nav_007_breadcrumbs | |
| F-PAGE-001 | 홈의 제목 · 소개 문구 · 링크 | bakerydemo/base/models.py:HomePage · bakerydemo/templates/base/home_page.html | T-PAGE-001-FUNC-001 → test_page_001_home_title_and_cta | |
| F-PAGE-002 | 홈의 추천 섹션 빵 미리보기 | bakerydemo/base/models.py:HomePage · bakerydemo/templates/base/home_page.html | T-PAGE-002-FUNC-001 → test_page_002_home_featured_breads | |
| F-PAGE-003 | 홈 본문(StreamField)의 글과 링크 | bakerydemo/base/models.py:HomePage · bakerydemo/base/blocks.py | T-PAGE-003-FUNC-001 → test_page_003_home_body_links | 본문 저장 방식이 마이그레이션으로 바뀜(gap.md C3) |
| F-PAGE-004 | 소개 화면의 제목 · 본문 · 링크 | bakerydemo/base/models.py:StandardPage · bakerydemo/templates/base/standard_page.html · bakerydemo/base/blocks.py | T-PAGE-004-FUNC-001 → test_page_004_about | |
| F-PAGE-005 | 갤러리의 이미지와 캡션 | bakerydemo/base/models.py:GalleryPage · bakerydemo/templates/base/gallery_page.html · bakerydemo/base/templatetags/gallery_tags.py · bakerydemo/templates/tags/gallery.html | T-PAGE-005-FUNC-001 → test_page_005_gallery | |
| F-BLOG-001 | 블로그 목록이 최신순이고 태그 단추가 있다 | bakerydemo/blog/models.py:BlogIndexPage · bakerydemo/templates/blog/blog_index_page.html | T-BLOG-001-FUNC-001 → test_blog_001_list_order_and_tags ; T-BLOG-001-INT-001 → test_blog_001_int_unpublished_page_everywhere | |
| F-BLOG-002 | 태그를 누르면 그 태그의 글만 남는다 | bakerydemo/blog/models.py:BlogIndexPage.tag_archive · bakerydemo/blog/models.py:BlogIndexPage.get_posts · bakerydemo/templates/blog/blog_index_page.html | T-BLOG-002-FUNC-001 → test_blog_002_tag_filters | |
| F-BLOG-003 | 원본 버그: 쿼리 문자열 태그는 무시된다 | bakerydemo/blog/models.py:BlogIndexPage | T-BLOG-003-FUNC-001 → test_blog_003_query_string_tag_is_ignored | ⚠ 지킨다 |
| F-BLOG-004 | 없는 태그 · 태그 목록 경로는 블로그 목록으로 되돌아간다 | bakerydemo/blog/models.py:BlogIndexPage.tag_archive | T-BLOG-004-FUNC-001 → test_blog_004_missing_tag_redirects | |
| F-BLOG-005 | 글 상세의 제목 · 소제목 · 저자 · 날짜 · 태그 링크 | bakerydemo/blog/models.py:BlogPage · bakerydemo/templates/blog/blog_page.html | T-BLOG-005-FUNC-001 → test_blog_005_detail | ⚠ 태그 링크에 끝 슬래시 없음 |
| F-BREAD-001 | 목록에 빵마다 원산지 · 종류가 보인다 | bakerydemo/breads/models.py:BreadsIndexPage · bakerydemo/templates/breads/breads_index_page.html | T-BREAD-001-FUNC-001 → test_bread_001_list_origin_and_type | |
| F-BREAD-002 | 쪽 나눔 표시와 쪽 번호 처리 | bakerydemo/breads/models.py:BreadsIndexPage · bakerydemo/templates/breads/breads_index_page.html · bakerydemo/templates/includes/pagination.html | T-BREAD-002-FUNC-001 → test_bread_002_pagination | |
| F-BREAD-003 | 상세의 원산지 · 종류 | bakerydemo/breads/models.py:BreadPage · bakerydemo/templates/breads/bread_page.html | T-BREAD-003-FUNC-001 → test_bread_003_detail | |
| F-BREAD-004 | 카드가 그 빵 상세로 연결된다 | bakerydemo/templates/breads/breads_index_page.html | T-BREAD-004-FUNC-001 → test_bread_004_card_links | |
| F-LOCATION-001 | 매장 목록이 이름순이고 주소와 Map 링크가 있다 | bakerydemo/locations/models.py:LocationsIndexPage · bakerydemo/templates/locations/locations_index_page.html | T-LOCATION-001-FUNC-001 → test_location_001_list | |
| F-LOCATION-002 | 영업 상태 문구(시각 고정) | bakerydemo/locations/models.py:LocationPage.is_open · bakerydemo/templates/locations/location_page.html | T-LOCATION-002-FUNC-001 → test_location_002_open_status | ⏱ 서버의 naive 시각 |
| F-LOCATION-003 | 요일별 영업시간 표 | bakerydemo/locations/models.py:LocationOperatingHours · bakerydemo/templates/locations/location_page.html | T-LOCATION-003-FUNC-001 → test_location_003_hours_table | |
| F-LOCATION-004 | 상세의 주소와 본문 | bakerydemo/locations/models.py:LocationPage · bakerydemo/templates/locations/location_page.html | T-LOCATION-004-FUNC-001 → test_location_004_address_and_body | |
| F-LOCATION-005 | 상세의 지도 값 | bakerydemo/locations/models.py:LocationPage.get_context · bakerydemo/templates/locations/location_page.html | T-LOCATION-005-FUNC-001 → test_location_005_map_values | |
| F-SEARCH-001 | 검색 결과(빵 · 블로그 · 매장) | bakerydemo/search/views.py · bakerydemo/templates/search/search_results.html | T-SEARCH-001-FUNC-001 → test_search_001_results ; T-BLOG-001-INT-001 → test_blog_001_int_unpublished_page_everywhere | decisions.md 6번(Bagel) |
| F-SEARCH-002 | 맞는 것이 없으면 「No results found」 | bakerydemo/search/views.py · bakerydemo/templates/search/search_results.html | T-SEARCH-002-FUNC-001 → test_search_002_no_results | |
| F-SEARCH-003 | 검색어가 비면 안내 문구 | bakerydemo/search/views.py · bakerydemo/templates/search/search_results.html | T-SEARCH-003-FUNC-001 → test_search_003_empty_query | |
| F-SEARCH-004 | 쪽 번호 초과는 오류 없이 응답 | bakerydemo/search/views.py | T-SEARCH-004-FUNC-001 → test_search_004_page_out_of_range | |
| F-SEARCH-005 | 검색하면 검색어와 일별 조회수가 기록된다 | bakerydemo/search/views.py | T-SEARCH-005-FUNC-001 → test_search_005_hit_recorded | ⚠ 읽기 화면이 DB에 쓴다(decisions.md 8번) |
| F-CONTACT-001 | 문의 폼의 칸 | bakerydemo/base/models.py:FormPage · bakerydemo/base/models.py:FormField · bakerydemo/templates/base/form_page.html | T-CONTACT-001-FUNC-001 → test_contact_001_form_fields | |
| F-CONTACT-002 | 잘못된 입력은 저장되지 않고 같은 폼이 다시 나온다 | bakerydemo/base/models.py:FormPage · bakerydemo/templates/base/form_page.html | T-CONTACT-002-FUNC-001 → test_contact_002_invalid_input | ⚠ 오류 문구는 빈 폼일 때만 보인다 |
| F-CONTACT-003 | 올바른 입력은 감사 화면과 제출 1건 | bakerydemo/base/models.py:FormPage · bakerydemo/templates/base/form_page_landing.html | T-CONTACT-003-FUNC-001 → test_contact_003_valid_submission | |
| F-CONTACT-004 | 올바른 입력은 알림 메일 1통 | bakerydemo/base/models.py:FormPage | T-CONTACT-004-FUNC-001 → test_contact_004_mail | |
| F-API-001 | 페이지 목록 | bakerydemo/api.py · bakerydemo/urls.py | T-API-001-FUNC-001 → test_api_001_pages_list ; T-BLOG-001-INT-001 → test_blog_001_int_unpublished_page_everywhere | ⚠ html_url 호스트는 사이트 설정 값 |
| F-API-002 | 쪽 나눔과 limit 제한 | bakerydemo/api.py | T-API-002-FUNC-001 → test_api_002_paging_and_limit | |
| F-API-003 | 페이지 하나와 없는 id | bakerydemo/api.py | T-API-003-FUNC-001 → test_api_003_page_detail | |
| F-API-004 | type으로 거른다 | bakerydemo/api.py | T-API-004-FUNC-001 → test_api_004_type_filter | |
| F-API-005 | 이미지 목록 | bakerydemo/api.py | T-API-005-FUNC-001 → test_api_005_images | |
| F-API-006 | 문서 목록(0건) | bakerydemo/api.py | T-API-006-FUNC-001 → test_api_006_documents | |
| F-DATA-001 | 페이지 31(공개 31) | bakerydemo/base/fixtures/bakerydemo.json | T-DATA-001-FUNC-001 → test_data_001_pages | |
| F-DATA-002 | 이미지 37 | bakerydemo/base/fixtures/bakerydemo.json · bakerydemo/base/fixtures/media/original_images | T-DATA-002-FUNC-001 → test_data_002_images | |
| F-DATA-003 | 문의 제출 1건 | bakerydemo/base/fixtures/bakerydemo.json | T-DATA-003-FUNC-001 → test_data_003_form_submissions | |
| F-DATA-004 | 앱 데이터 수 | bakerydemo/base/fixtures/bakerydemo.json | T-DATA-004-FUNC-001 → test_data_004_records | |
| F-DATA-005 | 검색 색인 객체 수 | bakerydemo/base/management/commands/load_initial_data.py · bakerydemo/settings/base.py | T-DATA-005-FUNC-001 → test_data_005_search_index | |
