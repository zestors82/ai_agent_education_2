"""NAV — 메뉴 · 머리글 · 푸터 · 오류 화면 · 사이트맵 (docs/FEATURE_CHECKLIST.md)."""


class NavCases:
    # F-NAV-001 · T-NAV-001-FUNC-001 — 위 메뉴로 각 화면에 간다
    def test_nav_001_menu_items_and_pages(self):
        # Given: 예제 페이지 트리(메뉴 표시 페이지 6개)
        rows = [  # (이름, 주소, 기대 응답 코드)
            ("정상: 홈", "/", 200), ("정상: Breads", "/breads/", 200), ("정상: Locations", "/locations/", 200),
            ("정상: Blog", "/blog/", 200), ("정상: Gallery", "/gallery/", 200), ("정상: Contact Us", "/contact-us/", 200), ("정상: About", "/about/", 200),
        ]
        # When · Then: 항목 6개가 이 순서와 주소로 있고, 각 화면이 응답 200이다
        menu = self.out["menu_nav"]["items"]
        self.assertEqual(menu, [["Breads", "/breads/"], ["Locations", "/locations/"], ["Blog", "/blog/"], ["Gallery", "/gallery/"], ["Contact Us", "/contact-us/"], ["About", "/about/"]], "위 메뉴 항목(글, 주소)")
        for name, url, status in rows:
            with self.subTest(name):
                self.assertEqual(self.out["menu_pages_status"][url], status, f"{url} 응답 코드")
        self.same_as_original("menu_nav")
        self.same_as_original("menu_pages_status")

    # F-NAV-002 · T-NAV-002-FUNC-001 — ☰ 단추가 위 메뉴를 가리킨다(열림 동작은 브라우저 확인)
    def test_nav_002_mobile_toggle_markup(self):
        # Given · When: 홈의 머리글
        menu = self.out["menu_nav"]
        # Then: ☰ 단추 이름과 가리키는 메뉴 id, 메뉴 id
        self.assertEqual(menu["toggle"], {"aria-label": "Mobile menu", "target": "#main-navigation"}, "☰ 단추")
        self.assertEqual(menu["nav_id"], "main-navigation", "위 메뉴 id")

    # F-NAV-003 · T-NAV-003-FUNC-001 — 머리글 검색 폼이 /search로 q를 GET으로 보낸다
    def test_nav_003_header_search_form(self):
        form = self.out["nav_search_form"]
        self.assertEqual((form["action"], form["method"], form["name"]), ("/search", "get", "q"), "검색 폼(보낼 곳, 방식, 입력 이름)")
        self.same_as_original("nav_search_form")

    # F-NAV-004 · T-NAV-004-FUNC-001 — 없는 주소는 「Page not found」 404 화면이다
    def test_nav_004_not_found(self):
        rows = [("비정상: 없는 최상위 주소", "/zzz/"), ("비정상: 비슷한 이름", "/breadz/"), ("비정상: 없는 하위 주소", "/breads/zzz/")]
        for name, url in rows:
            with self.subTest(name):
                self.assertEqual(self.out["error_404_urls"][url], [404, True], f"{url}(응답 코드, 안내 제목 있음)")
        self.assertIn("Sorry, this page could not be found.", self.out["error_404"]["text"], "404 안내 문구")
        self.same_as_original("error_404_urls")
        self.same_as_original("error_404")

    # F-NAV-005 · T-NAV-005-FUNC-001 — 사이트맵이 공개 페이지를 알려 준다
    def test_nav_005_sitemap(self):
        self.assertEqual(self.out["sitemap"]["status"], 200, "사이트맵 응답 코드")
        self.assertEqual(self.out["sitemap"]["entries"], 30, "사이트맵 항목 수(개)")
        self.same_as_original("sitemap")

    # F-NAV-006 · T-NAV-006-FUNC-001 — 푸터의 저작권 문구와 인용문
    def test_nav_006_footer_text(self):
        footer = " ".join(self.out["footer"])
        self.assertIn("Copyright", footer, "푸터 저작권")
        self.assertIn("All rights reserved.", footer, "푸터 저작권 문구")
        self.same_as_original("footer")

    # F-NAV-007 · T-NAV-007-FUNC-001 — 하위 페이지에 브레드크럼 길잡이가 있다
    def test_nav_007_breadcrumbs(self):
        for url, lines in self.out["breadcrumbs"].items():
            with self.subTest(url):
                self.assertTrue(lines, f"{url}의 브레드크럼")
        self.same_as_original("breadcrumbs")
