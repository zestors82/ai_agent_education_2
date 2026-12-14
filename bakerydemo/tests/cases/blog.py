"""BLOG — 블로그."""

TITLES = ["The Great Icelandic Baking Show", "Desserts with Benefits", "Bread and Circuses", "The Joy of (Baking) Soda",
          "The Greatest Thing Since Sliced Bread", "Tracking Wild Yeast"]


class BlogCases:
    # F-BLOG-001 · T-BLOG-001-FUNC-001 — 목록이 최신순이고 태그 단추가 있다
    def test_blog_001_list_order_and_tags(self):
        text = self.out["blog_list"]["text"]
        self.assertEqual([line for line in text if line in TITLES], TITLES, "글 순서(최신순)")
        for tag in ["baking", "dessert", "fermentation", "fire", "grain", "sandwich", "soda", "yeast"]:
            with self.subTest(tag):
                self.assertIn(tag, text, f"태그 단추 {tag}")
        self.same_as_original("blog_list")

    # F-BLOG-002 · T-BLOG-002-FUNC-001 — 태그를 누르면 그 태그의 글만 남는다
    def test_blog_002_tag_filters(self):
        rows = [  # (이름, 태그, 기대 글 순서)
            ("정상: yeast(3건)", "yeast", ["Tracking Wild Yeast", "Bread and Circuses", "The Joy of (Baking) Soda"]),
            ("경계: 글이 1건인 baking", "baking", ["The Greatest Thing Since Sliced Bread"]),
            ("경계: 글이 1건인 fire", "fire", ["Bread and Circuses"]),
        ]
        for name, tag, titles in rows:
            with self.subTest(name):
                text = self.out[f"blog_tag_{tag}"]["text"]
                self.assertIn("Viewing all blog posts by", text, "태그 화면 제목")
                self.assertEqual([t for t in text if t in TITLES], titles, f"{tag} 글")
                self.same_as_original(f"blog_tag_{tag}")

    # F-BLOG-003 · T-BLOG-003-FUNC-001 — 원본 버그: 쿼리 문자열 태그는 무시된다(지킨다)
    def test_blog_003_query_string_tag_is_ignored(self):
        self.assertTrue(self.out["blog_query_tag_is_ignored"], "?tag=yeast는 전체 목록과 같아야 한다")
        self.same_as_original("blog_query_tag_is_ignored")

    # F-BLOG-004 · T-BLOG-004-FUNC-001 — 없는 태그 · 태그 목록 경로는 블로그 목록으로 되돌아간다
    def test_blog_004_missing_tag_redirects(self):
        for name, url in [("비정상: 없는 태그", "/blog/tags/zzz/"), ("누락: 태그 없는 경로", "/blog/tags/")]:
            with self.subTest(name):
                self.assertEqual(self.out["blog_tag_missing"][url], [302, "/blog/"], f"{url}(응답 코드, 이동할 곳)")
        self.same_as_original("blog_tag_missing")

    # F-BLOG-005 · T-BLOG-005-FUNC-001 — 글 상세의 제목 · 소제목 · 저자 · 날짜 · 태그 링크
    def test_blog_005_detail(self):
        detail = self.out["blog_detail_wild_yeast"]
        for text in ["Tracking Wild Yeast", "The art of cultivating yeast", "Roberta Johnson", "Jan. 12, 2019"]:
            with self.subTest(text):
                self.assertIn(text, detail["text"], f"글 상세 {text}")
        self.assertEqual(detail["links"], [["yeast", "/blog/tags/yeast"], ["fermentation", "/blog/tags/fermentation"]], "태그 링크(원본은 끝 슬래시가 없다)")
        self.same_as_original("blog_detail_wild_yeast")
