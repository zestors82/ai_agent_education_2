"""DATA — 데이터 보존, 그리고 비공개 페이지가 여러 화면에 미치는 영향(INT)."""


class DataCases:
    # F-DATA-001 · T-DATA-001-FUNC-001 — 페이지 31(공개 31)
    def test_data_001_pages(self):
        self.assertEqual((self.out["data_counts"]["pages"], self.out["data_counts"]["live_pages"]), (31, 31), "페이지 수 · 공개 페이지 수(개)")

    # F-DATA-002 · T-DATA-002-FUNC-001 — 이미지 37
    def test_data_002_images(self):
        self.assertEqual(self.out["data_counts"]["images"], 37, "이미지 수(개)")

    # F-DATA-003 · T-DATA-003-FUNC-001 — 문의 제출 1건
    def test_data_003_form_submissions(self):
        self.assertEqual(self.out["data_counts"]["form_submissions"], 1, "문의 제출 수(건)")
        self.same_as_original("data_counts")

    # F-DATA-004 · T-DATA-004-FUNC-001 — 앱 데이터 수
    def test_data_004_records(self):
        rows = [("빵", "breads.BreadPage", 11), ("블로그", "blog.BlogPage", 6), ("매장", "locations.LocationPage", 6),
                ("영업시간", "locations.LocationOperatingHours", 42), ("사람", "base.People", 4), ("태그", "taggit.Tag", 13), ("사용자", "auth.User", 1)]
        for name, label, count in rows:
            with self.subTest(name):
                self.assertEqual(self.out["data_records"][label], count, f"{name} 수(개)")
        self.same_as_original("data_records")

    # F-DATA-005 · T-DATA-005-FUNC-001 — 검색 색인 객체 수
    def test_data_005_search_index(self):
        self.assertEqual(self.out["search_index_entries"], 72, "검색 색인 객체 수(개)")
        self.same_as_original("search_index_entries")

    # F-BLOG-001 · T-BLOG-001-INT-001 (F-API-001 · F-NAV-005 · F-SEARCH-001과 연계) — 비공개로 바꾸면 목록 · 상세 · API · 사이트맵 · 검색에서 모두 빠진다
    def test_blog_001_int_unpublished_page_everywhere(self):
        effects = self.out["unpublished_effects"]
        self.assertEqual(effects, {"api_total": 29, "detail_status": 404, "in_blog_list": False, "search_yeast_blog": False, "sitemap_entries": 29},
                         "비공개 글의 영향(화면 · API · 사이트맵 · 검색)")
        self.same_as_original("unpublished_effects")
