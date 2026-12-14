"""기능 중심 테스트 — docs/FEATURE_CHECKLIST.md의 기능 ID마다 테스트를 둔다(고치기 전후 모두 통과해야 한다).

기준은 2022년 원본이 실제로 낸 출력이다(tests/expected/). 원본의 버그도 지킨다. 기준은 docs/TEST_STANDARD.md.
- 도메인별 테스트는 tests/cases/<도메인>.py의 믹스인에 있다. 이 파일은 그것을 한 클래스로 모아, 예제 데이터와 화면 수집을 클래스당 한 번만 한다(Fixture).
- 테스트 이름 `test_<도메인>_<NNN>_…`, 테스트 위 주석 `F-… · T-…`가 docs/FEATURE_MAP.md의 ID와 이어진다.
"""

from django.test import Client, TestCase

from tests.cases.api import ApiCases
from tests.cases.blog import BlogCases
from tests.cases.bread import BreadCases
from tests.cases.contact import ContactCases
from tests.cases.data import DataCases
from tests.cases.location import LocationCases
from tests.cases.nav import NavCases
from tests.cases.page import PageCases
from tests.cases.search import SearchCases
from tests.helpers import collect, expected, jsonable, load_example_data


class FeatureTests(NavCases, PageCases, BlogCases, BreadCases, LocationCases, SearchCases, ContactCases, ApiCases, DataCases, TestCase):
    @classmethod
    def setUpTestData(cls):
        # Fixture: 원본 서버와 같은 예제 데이터 + 화면 · API 수집(한 번)
        load_example_data()
        cls.out = jsonable(collect(Client()))

    def same_as_original(self, name):
        self.assertEqual(self.out[name], expected(name), f"{name}: 원본이 낸 출력과 다르다")
