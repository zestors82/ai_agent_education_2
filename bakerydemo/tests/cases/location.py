"""LOCATION — 매장. 영업 상태는 서버의 지금 시각에 기대므로 시각을 고정해 확인한다."""

OPEN = "This location is currently open"


class LocationCases:
    # F-LOCATION-001 · T-LOCATION-001-FUNC-001 — 목록이 이름순이고 주소와 Map 링크가 있다
    def test_location_001_list(self):
        text = self.out["locations_list"]["text"]
        names = ["Akranes", "Hof", "Höfn", "Reykjavik", "Selfoss", "Vik"]
        self.assertEqual([line for line in text if line in names], names, "매장 순서(이름순)")
        self.assertIn("Laugavegur 36, 101 Reykjavík, Iceland", text, "Reykjavik 주소(비ASCII 포함)")
        self.assertEqual(len([line for line in text if line == "Map"]), 6, "Map 링크 수(개)")
        self.same_as_original("locations_list")

    # F-LOCATION-002 · T-LOCATION-002-FUNC-001 — 영업 상태 문구(시각 고정)
    def test_location_002_open_status(self):
        rows = [  # (이름, 스냅샷 키, 기대: 영업 중 문구가 있나)
            ("정상: 수요일 10:00 영업 중", "location_detail_open", True),
            ("정상: 수요일 03:00 개점 전", "location_detail_closed", False),
        ]
        for name, key, is_open in rows:
            with self.subTest(name):
                self.assertEqual(OPEN in " ".join(self.out[key]["text"]), is_open, name)
                self.same_as_original(key)
        # 경계: 개점 정각 · 마감 정각은 영업 중, 1분 전 · 1분 뒤는 아님(WED 6 a.m. – 6 p.m.)
        self.assertEqual(self.out["location_hours_boundaries"], {"05:59": False, "06:00": True, "12:00": True, "18:00": True, "18:01": False}, "경계 시각별 영업 중 여부")
        self.assertEqual(self.out["location_sunday_reykjavik"], 0, "일요일 10:00(Reykjavik 일요일 시간표 밖)은 영업 중 문구가 없다")
        self.same_as_original("location_hours_boundaries")
        self.same_as_original("location_sunday_reykjavik")

    # F-LOCATION-003 · T-LOCATION-003-FUNC-001 — 요일별 영업시간 표
    def test_location_003_hours_table(self):
        rows = [  # (이름, 스냅샷 키, 기대 글 조각)
            ("정상: Reykjavik 월~금", "location_detail_open", ["MON : 9 a.m. - 6 p.m.", "TUES : 9 a.m. - 8 p.m.", "WED : 6 a.m. - 6 p.m.", "THUR : 9 a.m. - 10 p.m.", "FRI : 9 a.m. - 6 p.m."]),
            ("경계: Hofn 일요일 휴무 Closed", "location_detail_hofn", ["SUN : Closed", "SAT : 9 a.m. - 1 p.m."]),
            ("경계: London noon 표기와 금요일 휴무", "location_detail_london", ["SUN : 9 a.m. - noon", "FRI : Closed"]),
        ]
        for name, key, pieces in rows:
            with self.subTest(name):
                text = " ".join(self.out[key]["text"])
                for piece in pieces:
                    self.assertIn(piece, text, f"{name}: {piece}")
                self.same_as_original(key)

    # F-LOCATION-004 · T-LOCATION-004-FUNC-001 — 상세의 주소와 본문
    def test_location_004_address_and_body(self):
        text = " ".join(self.out["location_detail_hofn"]["text"])
        self.assertIn("Address Hafnarbraut, 780 Höfn í Hornafirði, Iceland", text, "Höfn 주소")
        self.assertIn("Now with sugar", " ".join(self.out["location_detail_london"]["text"]), "London 본문 소제목")

    # F-LOCATION-005 · T-LOCATION-005-FUNC-001 — 상세의 지도 값(위도 · 경도 · 지도 키)
    def test_location_005_map_values(self):
        self.assertEqual(self.out["location_map_reykjavik"], {"has_key": True, "lat": "64.144018", "lng": "-21.950953"}, "Reykjavik 지도 값")
        self.same_as_original("location_map_reykjavik")
