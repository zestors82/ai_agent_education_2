"""SEARCH — 검색. `bread` 검색의 Bagel은 원본의 id 충돌 버그라 새 판에서 빠지기로 받았다(notes/decisions.md 6번)."""


class SearchCases:
    # F-SEARCH-001 · T-SEARCH-001-FUNC-001 — 검색 결과(빵 · 블로그 · 매장)
    def test_search_001_results(self):
        bread = " | ".join(self.out["search_bread"]["text"])
        self.assertIn("You searched for “bread”", bread, "검색어 문구")
        for title in ["Black bread", "Bread and Circuses", "The Great Icelandic Baking Show", "The Joy of (Baking) Soda", "The Greatest Thing Since Sliced Bread"]:
            with self.subTest(title):
                self.assertIn(title, bread, f"bread 검색 결과 {title}")
        self.assertIn("Anadama", self.out["search_anadama"]["text"], "anadama 검색 결과")
        self.assertIn("Reykjavik", self.out["search_reykjavik"]["text"], "reykjavik 검색 결과")
        for query in ("bread", "anadama", "reykjavik"):
            self.same_as_original(f"search_{query}")

    # F-SEARCH-002 · T-SEARCH-002-FUNC-001 — 맞는 것이 없으면 「No results found」
    def test_search_002_no_results(self):
        self.assertIn("No results found", self.out["search_nonexistentzzz"]["text"], "없는 단어")
        self.same_as_original("search_nonexistentzzz")

    # F-SEARCH-003 · T-SEARCH-003-FUNC-001 — 검색어가 비면 안내 문구
    def test_search_003_empty_query(self):
        for name, key in [("누락: q 없음", "search_no_query"), ("누락: q 빈 값", "search_empty_query")]:
            with self.subTest(name):
                self.assertIn("You didn’t search for anything!", self.out[key]["text"], name)
                self.same_as_original(key)

    # F-SEARCH-004 · T-SEARCH-004-FUNC-001 — 쪽 번호 초과는 오류 없이 응답
    def test_search_004_page_out_of_range(self):
        self.assertEqual(self.out["search_page_far"]["status"], 200, "쪽 번호 초과(99) 응답 코드")
        self.same_as_original("search_page_far")

    # F-SEARCH-005 · T-SEARCH-005-FUNC-001 — 검색하면 검색어와 일별 조회수가 기록된다
    def test_search_005_hit_recorded(self):
        self.assertEqual(self.out["search_hit_recorded"], {"new_daily_hits": 1, "new_queries": 1, "zebra_hits": 1}, "새 검색어 · 조회 기록(건)")
        self.same_as_original("search_hit_recorded")
