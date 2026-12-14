"""기능 중심 테스트 — notes/keep.md의 줄마다 테스트 하나(고치기 전후 모두 통과해야 한다).

기준은 2022년 원본이 실제로 낸 출력이다(tests/expected/). 원본의 버그도 지킨다.
각 테스트는 (1) keep.md에 적은 값을 글자 그대로 확인하고 (2) 화면에서 뽑은 글 · 순서 · 링크 · 응답 코드가 원본 기록과 같은지 견준다.
테스트 데이터는 원본 서버와 같은 예제 데이터(load_initial_data의 fixture)이고, 매장 영업 상태는 시각을 고정한다.
"""

from django.test import Client, TestCase

from tests.helpers import collect, expected, jsonable, load_example_data


class FeatureTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_example_data()
        cls.out = jsonable(collect(Client()))

    def same_as_original(self, name):
        self.assertEqual(self.out[name], expected(name), f"{name}: 원본이 낸 출력과 다르다")

    # 기능: 메뉴 — 홈 `/`을 열면 「Welcome to the Wagtail Bakery!」가 보이고, 위 메뉴로 각 화면에 간다(모두 200, 없는 주소는 404)
    def test_menu_home_and_pages(self):
        self.assertEqual(self.out["menu_home"]["status"], 200, "홈 응답 코드")
        self.assertIn("Welcome to the Wagtail Bakery!", self.out["menu_home"]["text"], "홈 제목")
        self.assertEqual(
            self.out["menu_pages_status"],
            {"/": 200, "/breads/": 200, "/locations/": 200, "/blog/": 200, "/gallery/": 200, "/contact-us/": 200, "/about/": 200, "/zzz/": 404},
            "메뉴 화면의 응답 코드",
        )
        self.same_as_original("menu_home")
        self.same_as_original("menu_pages_status")

    # 기능: 메뉴 — 좁은 화면에서 ☰ 단추를 누르면 메뉴가 열린다(단추와 위 메뉴 항목이 같은 이름 · 주소로 있다)
    def test_menu_toggle_and_items(self):
        menu = self.out["menu_nav"]
        self.assertEqual(menu["toggle"]["aria-label"], "Mobile menu", "☰ 단추 이름")
        self.assertEqual(menu["toggle"]["target"], "#main-navigation", "☰ 단추가 여는 메뉴")
        self.assertEqual(menu["nav_id"], "main-navigation", "위 메뉴")
        self.assertEqual([item[0] for item in menu["items"]], ["Breads", "Locations", "Blog", "Gallery", "Contact Us", "About"], "위 메뉴 항목")
        self.same_as_original("menu_nav")

    # 기능: 블로그 목록 — `/blog/`를 열면 글이 최신순으로 나오고 위쪽에 태그 단추가 있다
    def test_blog_list_order_and_tags(self):
        text = self.out["blog_list"]["text"]
        titles = [
            "The Great Icelandic Baking Show",
            "Desserts with Benefits",
            "Bread and Circuses",
            "The Joy of (Baking) Soda",
            "The Greatest Thing Since Sliced Bread",
            "Tracking Wild Yeast",
        ]
        self.assertEqual([line for line in text if line in titles], titles, "글 순서")
        for tag in ["baking", "dessert", "fermentation", "fire", "grain", "sandwich", "soda", "yeast"]:
            self.assertIn(tag, text, f"태그 단추 {tag}")
        self.same_as_original("blog_list")

    # 기능: 블로그 태그 — 태그 단추를 누르면 그 태그의 글만 남는다(주소 `/blog/tags/<태그>/`)
    def test_blog_tag_filters(self):
        yeast = self.out["blog_tag_yeast"]["text"]
        self.assertIn("Viewing all blog posts by", yeast, "태그 화면 제목")
        self.assertEqual([t for t in yeast if t in ("Tracking Wild Yeast", "Bread and Circuses", "The Joy of (Baking) Soda")],
                         ["Tracking Wild Yeast", "Bread and Circuses", "The Joy of (Baking) Soda"], "yeast 글")
        self.assertIn("The Greatest Thing Since Sliced Bread", self.out["blog_tag_baking"]["text"], "baking 글")
        self.assertIn("Bread and Circuses", self.out["blog_tag_fire"]["text"], "fire 글")
        for tag in ("yeast", "baking", "fire"):
            self.same_as_original(f"blog_tag_{tag}")

    # 기능: 원본의 버그 — `/blog/?tag=yeast`처럼 쿼리 문자열로 주면 필터되지 않고 전체 글이 나온다(지킨다)
    def test_blog_query_string_tag_is_ignored(self):
        self.assertTrue(self.out["blog_query_tag_is_ignored"], "쿼리 문자열 태그는 무시되어 전체 목록과 같아야 한다")
        self.same_as_original("blog_query_tag_is_ignored")

    # 기능: 빵 — `/breads/`에 빵마다 원산지(Origin)와 종류(Type)가 보인다
    def test_breads_origin_and_type(self):
        text = self.out["breads_list"]["text"]
        joined = " | ".join(text)
        self.assertIn("Bolani | Origin | Afghanistan | Type | Flatbread", joined, "Bolani")
        self.assertIn("Black bread | Origin | Scandinavia | Type | Rye bread", joined, "Black bread")
        self.assertIn("Bhakri | Origin | India Pakistan | Type | Unleavened Flatbread", joined, "Bhakri(원산지 둘)")
        self.assertIn("Appam | Origin | India (Kerala) Sri Lanka | Type | Varies widely", joined, "Appam")
        self.assertIn("Arepa | Origin | South America (Northern) | Type | Cornbread", joined, "Arepa")
        self.assertEqual(len([line for line in text if line == "Origin"]), 11, "한 쪽의 빵 수")
        detail = " | ".join(self.out["bread_detail_bolani"]["text"])
        self.assertIn("Origin | Afghanistan | Type | Flatbread", detail, "빵 상세 Bolani")
        self.same_as_original("breads_list")
        self.same_as_original("bread_detail_bolani")

    # 기능: 매장 — `/locations/`에 매장 여섯의 주소가 보인다
    def test_locations_list(self):
        text = self.out["locations_list"]["text"]
        names = ["Akranes", "Hof", "Höfn", "Reykjavik", "Selfoss", "Vik"]
        self.assertEqual([line for line in text if line in names], names, "매장 순서")
        self.assertIn("Laugavegur 36, 101 Reykjavík, Iceland", text, "Reykjavik 주소")
        self.assertEqual(len([line for line in text if line == "Map"]), 6, "Map 링크 수")
        self.same_as_original("locations_list")

    # 기능: 매장 — 매장 상세에 영업 상태 문구와 요일별 영업시간이 보인다(시각을 고정해 확인)
    def test_location_status_and_hours(self):
        opened = self.out["location_detail_open"]["text"]
        closed = self.out["location_detail_closed"]["text"]
        self.assertIn("This location is currently open", opened, "수요일 10:00 영업 중 문구")
        self.assertNotIn("This location is currently open", closed, "수요일 03:00에는 영업 중 문구가 없다")
        hours = " ".join(opened)
        for line in ["MON : 9 a.m. - 6 p.m.", "TUES : 9 a.m. - 8 p.m.", "WED : 6 a.m. - 6 p.m.", "THUR : 9 a.m. - 10 p.m.", "FRI : 9 a.m. - 6 p.m."]:
            self.assertIn(line, hours, f"영업시간 {line}")
        self.same_as_original("location_detail_open")
        self.same_as_original("location_detail_closed")

    # 기능: 검색 — `/search/?q=`로 검색하면 맞는 글 · 빵 · 매장이 나온다
    def test_search_results(self):
        bread = " | ".join(self.out["search_bread"]["text"])
        self.assertIn("You searched for “bread”", bread, "검색어 문구")
        # 원본은 id 충돌 버그로 Bagel도 걸렸다. 새 판 동작을 받기로 했다(notes/decisions.md 6번)
        for title in ["Black bread", "Bread and Circuses", "The Great Icelandic Baking Show",
                      "The Joy of (Baking) Soda", "The Greatest Thing Since Sliced Bread"]:
            self.assertIn(title, bread, f"bread 검색 결과 {title}")
        self.assertIn("Anadama", self.out["search_anadama"]["text"], "anadama 검색 결과")
        self.assertIn("Reykjavik", self.out["search_reykjavik"]["text"], "reykjavik 검색 결과")
        self.assertIn("No results found", self.out["search_nonexistentzzz"]["text"], "없는 단어")
        for query in ("bread", "anadama", "reykjavik", "nonexistentzzz"):
            self.same_as_original(f"search_{query}")

    # 기능: 문의 — `/contact-us/`에 문의 폼이 있고, 빈 폼은 오류 문구가, 채워 보내면 감사 화면이 뜬다
    def test_contact_form_and_thanks(self):
        form = " | ".join(self.out["contact_form"]["text"])
        for label in ["Subject", "Your Name", "Your Email", "Purpose", "Comment", "Question", "Feedback", "Body"]:
            self.assertIn(label, form, f"문의 폼 {label}")
        self.assertIn("This field is required.", self.out["contact_invalid"]["text"], "빈 폼 오류 문구")
        self.assertEqual(self.out["contact_invalid"]["status"], 200, "빈 폼은 같은 화면에 머문다")
        self.assertEqual(self.out["contact_valid_new_submissions"], 1, "보낸 문의가 저장된 수(건)")
        self.assertNotIn("This field is required.", self.out["contact_valid"]["text"], "감사 화면에는 오류 문구가 없다")
        for name in ("contact_form", "contact_invalid", "contact_valid", "contact_valid_new_submissions"):
            self.same_as_original(name)

    # 기능: 외부 연동 API — `/api/v2/pages/` 응답의 항목 이름과 값이 그대로다
    def test_api_pages(self):
        first = self.out["api_pages_first"]
        self.assertEqual(first["json"]["meta"]["total_count"], 30, "페이지 총수")
        self.assertEqual(sorted(first["json"]["items"][0].keys()), ["id", "meta", "title"], "항목 이름")
        self.assertEqual((first["json"]["items"][0]["id"], first["json"]["items"][0]["meta"]["type"], first["json"]["items"][0]["title"]),
                         (60, "base.HomePage", "Welcome to the Wagtail Bakery!"), "첫 항목")
        self.assertEqual(self.out["api_pages_second"]["json"]["items"][0]["id"], 61, "둘째 쪽 첫 항목")
        self.assertEqual(self.out["api_pages_limit_error"]["json"], {"message": "limit cannot be higher than 20"}, "limit 오류 메시지")
        self.assertEqual(sorted(self.out["api_page_34"]["json"].keys()), ["id", "meta", "title"], "페이지 상세 항목 이름")
        for name in ("api_pages_first", "api_pages_second", "api_pages_limit_error", "api_page_34"):
            self.same_as_original(name)

    # 기능: 외부 연동 API — 이미지와 문서 목록의 총수가 그대로다
    def test_api_images_and_documents(self):
        self.assertEqual(self.out["api_images"]["json"]["meta"]["total_count"], 37, "이미지 총수")
        self.assertEqual(self.out["api_documents"]["json"]["meta"]["total_count"], 0, "문서 총수")
        self.same_as_original("api_images")
        self.same_as_original("api_documents")

    # 기능: 데이터 — DB의 페이지와 이미지가 그대로다(페이지 31 · 공개 31 · 이미지 37 · 문의 1건)
    def test_data_counts(self):
        counts = self.out["data_counts"]
        self.assertEqual(counts["pages"], 31, "페이지 수(개)")
        self.assertEqual(counts["live_pages"], 31, "공개 페이지 수(개)")
        self.assertEqual(counts["images"], 37, "이미지 수(개)")
        self.assertEqual(counts["form_submissions"], 1, "문의 제출 수(건)")
        self.same_as_original("data_counts")

    # 기능: 갤러리 — `/gallery/`에 캡션이 보인다
    def test_gallery(self):
        text = self.out["gallery"]["text"]
        for caption in ["Breads 1", "Breads 6", "Yeast", "Bedouins", "Ølandshvedebrød", "Soda Bread", "Sandwich Bread"]:
            self.assertIn(caption, text, f"갤러리 캡션 {caption}")
        self.same_as_original("gallery")

    # 기능: 소개 — `/about/`에 「Welcome to the Wagtail Demo Site!」와 본문이 보인다
    def test_about(self):
        self.assertIn("Welcome to the Wagtail Demo Site!", self.out["about"]["text"], "소개 제목")
        self.same_as_original("about")

    # 기능: 사이트맵 — `/sitemap.xml`이 응답 200이고 페이지를 가리킨다
    def test_sitemap(self):
        self.assertEqual(self.out["sitemap"]["status"], 200, "사이트맵 응답 코드")
        self.same_as_original("sitemap")

    # 기능: 오류 화면 — 없는 주소는 404 화면이다
    def test_error_404(self):
        self.assertEqual(self.out["error_404"]["status"], 404, "없는 주소 응답 코드")
        self.same_as_original("error_404")
