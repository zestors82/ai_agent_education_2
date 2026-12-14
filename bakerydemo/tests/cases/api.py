"""API — 외부 연동. 응답의 항목 이름과 값이 그대로여야 한다."""


class ApiCases:
    # F-API-001 · T-API-001-FUNC-001 — 페이지 목록
    def test_api_001_pages_list(self):
        first = self.out["api_pages_first"]["json"]
        self.assertEqual(first["meta"]["total_count"], 30, "페이지 총수(개)")
        self.assertEqual(sorted(first["items"][0].keys()), ["id", "meta", "title"], "항목 이름")
        self.assertEqual((first["items"][0]["id"], first["items"][0]["meta"]["type"], first["items"][0]["title"]), (60, "base.HomePage", "Welcome to the Wagtail Bakery!"), "첫 항목")
        self.same_as_original("api_pages_first")

    # F-API-002 · T-API-002-FUNC-001 — 쪽 나눔과 limit 제한
    def test_api_002_paging_and_limit(self):
        rows = [  # (이름, 스냅샷 키, 확인)
            ("경계: 둘째 쪽 첫 id", "api_pages_second"), ("경계: limit 21 이상", "api_pages_limit_error"), ("경계: offset 범위 밖", "api_offset_far"),
        ]
        self.assertEqual(self.out["api_pages_second"]["json"]["items"][0]["id"], 61, "둘째 쪽 첫 항목 id")
        self.assertEqual(self.out["api_pages_limit_error"]["json"], {"message": "limit cannot be higher than 20"}, "limit 오류 메시지")
        self.assertEqual(self.out["api_offset_far"]["json"]["items"], [], "offset 범위 밖 항목")
        for name, key in rows:
            with self.subTest(name):
                self.same_as_original(key)

    # F-API-003 · T-API-003-FUNC-001 — 페이지 하나와 없는 id
    def test_api_003_page_detail(self):
        self.assertEqual(sorted(self.out["api_page_34"]["json"].keys()), ["id", "meta", "title"], "상세 항목 이름")
        self.assertEqual((self.out["api_missing_id"]["status"], self.out["api_missing_id"]["json"]), (404, {"message": "No Page matches the given query."}), "없는 id(응답 코드, 메시지)")
        self.same_as_original("api_page_34")
        self.same_as_original("api_missing_id")

    # F-API-004 · T-API-004-FUNC-001 — type으로 거른다
    def test_api_004_type_filter(self):
        self.assertEqual(self.out["api_type_filter"], {"total_count": 6}, "블로그 페이지 수(개)")
        self.same_as_original("api_type_filter")

    # F-API-005 · T-API-005-FUNC-001 — 이미지 목록
    def test_api_005_images(self):
        self.assertEqual(self.out["api_images"]["json"]["meta"]["total_count"], 37, "이미지 총수(개)")
        self.same_as_original("api_images")

    # F-API-006 · T-API-006-FUNC-001 — 문서 목록(0건)
    def test_api_006_documents(self):
        self.assertEqual(self.out["api_documents"]["json"]["meta"]["total_count"], 0, "문서 총수(개)")
        self.same_as_original("api_documents")
