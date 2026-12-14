"""PAGE — 홈 · 소개 · 갤러리."""


class PageCases:
    # F-PAGE-001 · T-PAGE-001-FUNC-001 — 홈의 제목 · 소개 문구 · 링크
    def test_page_001_home_title_and_cta(self):
        home = self.out["menu_home"]
        self.assertEqual(home["status"], 200, "홈 응답 코드")
        self.assertIn("Welcome to the Wagtail Bakery!", home["text"], "홈 제목")
        self.assertIn("A sample site designed to demonstrate the capabilities of the Wagtail Content Management System.", home["text"], "홈 소개 문구")
        self.assertIn(["Learn more about Wagtail", "/about/"], home["links"], "홈의 링크")
        self.same_as_original("menu_home")

    # F-PAGE-002 · T-PAGE-002-FUNC-001 — 홈의 추천 섹션이 빵 미리보기 4개를 보인다
    def test_page_002_home_featured_breads(self):
        home = self.out["menu_home"]
        self.assertIn("Our most excellent bread", home["text"], "추천 섹션 제목")
        for name, slug in [("Anadama", "anadama-bread"), ("Anpan", "anpan"), ("Appam", "appam-hoppers"), ("Arepa", "arepa")]:
            with self.subTest(name):
                self.assertIn([name, f"/breads/{slug}/"], home["links"], f"추천 빵 링크 {name}")

    # F-PAGE-003 · T-PAGE-003-FUNC-001 — 홈 본문(StreamField)의 글과 링크
    def test_page_003_home_body_links(self):
        home = self.out["menu_home"]
        for text, href in [("staple food", "https://en.wikipedia.org/wiki/Staple_food"), ("dough", "https://en.wikipedia.org/wiki/Dough"), ("flour", "https://en.wikipedia.org/wiki/Flour")]:
            with self.subTest(text):
                self.assertIn([text, href], home["links"], f"홈 본문 링크 {text}")

    # F-PAGE-004 · T-PAGE-004-FUNC-001 — 소개 화면의 제목 · 본문 · 링크
    def test_page_004_about(self):
        about = self.out["about"]
        self.assertIn("About", about["text"], "소개 제목")
        self.assertIn("Welcome to the Wagtail Demo Site!", about["text"], "소개 본문 제목")
        self.assertIn(["tutorial", "https://docs.wagtail.org/en/stable/getting_started/index.html"], about["links"], "소개의 링크")
        self.same_as_original("about")

    # F-PAGE-005 · T-PAGE-005-FUNC-001 — 갤러리의 캡션
    def test_page_005_gallery(self):
        text = self.out["gallery"]["text"]
        for caption in ["Breads 1", "Breads 6", "Yeast", "Bedouins", "Ølandshvedebrød", "Soda Bread", "Sandwich Bread"]:
            with self.subTest(caption):
                self.assertIn(caption, text, f"갤러리 캡션 {caption}")
        self.same_as_original("gallery")
