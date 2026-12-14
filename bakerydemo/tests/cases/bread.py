"""BREAD — 빵."""


class BreadCases:
    # F-BREAD-001 · T-BREAD-001-FUNC-001 — 목록에 빵마다 원산지 · 종류가 보인다
    def test_bread_001_list_origin_and_type(self):
        joined = " | ".join(self.out["breads_list"]["text"])
        rows = [  # (이름, 기대 글)
            ("정상: Bolani", "Bolani | Origin | Afghanistan | Type | Flatbread"),
            ("정상: Black bread", "Black bread | Origin | Scandinavia | Type | Rye bread"),
            ("경계: 원산지 둘 Bhakri", "Bhakri | Origin | India Pakistan | Type | Unleavened Flatbread"),
            ("경계: 원산지 둘 Appam", "Appam | Origin | India (Kerala) Sri Lanka | Type | Varies widely"),
            ("경계: 기호가 든 원산지 Bagel", "Bagel | Origin | Polish/Ashkenazi Jewish | Type | Yeast bread"),
            ("정상: Arepa", "Arepa | Origin | South America (Northern) | Type | Cornbread"),
        ]
        for name, expected_text in rows:
            with self.subTest(name):
                self.assertIn(expected_text, joined, name)
        self.assertEqual(len([line for line in self.out["breads_list"]["text"] if line == "Origin"]), 11, "한 쪽의 빵 수(개)")
        self.same_as_original("breads_list")

    # F-BREAD-002 · T-BREAD-002-FUNC-001 — 쪽 나눔 표시와 쪽 번호 처리
    def test_bread_002_pagination(self):
        text = self.out["breads_list"]["text"]
        self.assertEqual(text[-4:], ["previous", "1", "(current)", "next"], "쪽 나눔 표시")
        self.assertEqual(self.out["breads_page_two"]["text"], text, "?page=2도 11건뿐이라 같은 화면")
        self.assertEqual(self.out["breads_page_far"], 200, "쪽 번호 초과(99)도 오류 없이 응답")
        self.same_as_original("breads_page_two")
        self.same_as_original("breads_page_far")

    # F-BREAD-003 · T-BREAD-003-FUNC-001 — 상세의 원산지 · 종류
    def test_bread_003_detail(self):
        rows = [("정상: Bolani", "bread_detail_bolani", "Origin | Afghanistan | Type | Flatbread"),
                ("정상: Anadama", "bread_detail_anadama", "Origin | United States (New England) | Type | Yeast bread")]
        for name, key, expected_text in rows:
            with self.subTest(name):
                self.assertIn(expected_text, " | ".join(self.out[key]["text"]), name)
                self.same_as_original(key)

    # F-BREAD-004 · T-BREAD-004-FUNC-001 — 카드가 그 빵 상세로 연결된다
    def test_bread_004_card_links(self):
        hrefs = [href for _, href in self.out["breads_list"]["links"]]
        for name, slug in [("정상: 이름과 같은 슬러그", "bolani"), ("경계: 슬러그가 이름과 다른 Baguette", "baguette-french-stick-french-bread"), ("경계: 슬러그가 이름과 다른 Appam", "appam-hoppers")]:
            with self.subTest(name):
                self.assertIn(f"/breads/{slug}/", hrefs, name)
