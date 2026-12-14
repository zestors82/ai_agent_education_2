"""기능 중심 테스트의 공통 부품 — 화면에서 유저가 보는 결과를 뽑아 기대값(tests/expected/)과 견준다.

기대값은 2022년 원본(태그 legacy-start · 원본 가상환경 .venv)이 실제로 낸 출력이다(tests/capture_expected.py가 한 번 썼다).
HTML의 세부가 아니라 유저가 보는 글 · 순서 · 링크 · 응답 코드를 뽑는다. 시각에 따라 바뀌는 값(매장 영업 상태)은 시각을 고정한다.
Wagtail 판이 달라도 불러 쓸 수 있도록 모델은 앱 라벨(wagtailcore · wagtailimages · wagtailforms)로 가져온다.
"""

import json
import os
from datetime import datetime as real_datetime
from html.parser import HTMLParser
from unittest import mock

from django.apps import apps
from django.conf import settings
from django.core.management import call_command

EXPECTED_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "expected")

# 매장 영업 상태는 지금 시각(서버의 naive 시각)으로 정해진다. Reykjavik은 수요일 6 a.m. ~ 6 p.m. 영업이다.
OPEN_NOW = real_datetime(2026, 12, 2, 10, 0)  # 수요일 10:00 — 영업 중
CLOSED_NOW = real_datetime(2026, 12, 2, 3, 0)  # 수요일 03:00 — 문 닫음

BLOCK_SKIP = {"script", "style", "svg"}


def load_example_data():
    """원본 서버와 같은 예제 데이터를 테스트 DB에 넣는다(load_initial_data에서 미디어 복사만 뺀 것)."""
    Site = apps.get_model("wagtailcore", "Site")
    Page = apps.get_model("wagtailcore", "Page")
    if Site.objects.filter(hostname="localhost").exists():
        Site.objects.get(hostname="localhost").delete()
    if Page.objects.filter(title="Welcome to your new Wagtail site!").exists():
        Page.objects.get(title="Welcome to your new Wagtail site!").delete()
    call_command("loaddata", os.path.join(settings.PROJECT_DIR, "base", "fixtures", "bakerydemo.json"), verbosity=0)
    call_command("update_index", verbosity=0)


class _MainReader(HTMLParser):
    """<main> 안의 글(줄 단위)과 링크(글, 주소)를 순서대로 읽는다. <main>이 없으면 문서 전체."""

    def __init__(self, region):
        super().__init__(convert_charrefs=True)
        self.region = region
        self.depth = 0  # region 안에 있는 동안 1 이상
        self.skip = 0
        self.lines = []
        self.links = []
        self._link = None

    def handle_starttag(self, tag, attrs):
        if tag == self.region:
            self.depth += 1
        if not self.depth:
            return
        if tag in BLOCK_SKIP:
            self.skip += 1
        if tag == "a" and not self.skip:
            self._link = {"href": dict(attrs).get("href", ""), "text": []}

    def handle_endtag(self, tag):
        if not self.depth:
            return
        if tag in BLOCK_SKIP and self.skip:
            self.skip -= 1
        if tag == "a" and self._link is not None:
            self.links.append([" ".join("".join(self._link["text"]).split()), self._link["href"]])
            self._link = None
        if tag == self.region:
            self.depth -= 1

    def handle_data(self, data):
        if not self.depth or self.skip:
            return
        text = " ".join(data.split())
        if text:
            self.lines.append(text)
            if self._link is not None:
                self._link["text"].append(text + " ")


def read_page(response):
    """응답에서 유저가 보는 것: 응답 코드 · 글(줄) · 링크(글, 주소)."""
    html = response.content.decode("utf-8")
    region = "main" if "<main" in html else "body"
    reader = _MainReader(region)
    reader.feed(html)
    return {"status": response.status_code, "text": reader.lines, "links": reader.links}


def read_menu(response):
    """머리글: ☰ 단추(이름 · 가리키는 메뉴)와 위 메뉴의 항목(글, 주소)."""
    html = response.content.decode("utf-8")

    class Header(HTMLParser):
        def __init__(self):
            super().__init__(convert_charrefs=True)
            self.toggle = None
            self.nav_depth = 0
            self.nav_id = None
            self.items = []
            self._a = None

        def handle_starttag(self, tag, attrs):
            attrs = dict(attrs)
            if tag == "button" and "navbar-toggle" in (attrs.get("class") or ""):
                self.toggle = {"aria-label": attrs.get("aria-label"), "target": attrs.get("data-target")}
            if tag == "nav" and attrs.get("id") == "main-navigation":
                self.nav_depth = 1
                self.nav_id = attrs.get("id")
            elif self.nav_depth and tag == "nav":
                self.nav_depth += 1
            if self.nav_depth and tag == "a" and attrs.get("href") and "caret-custom" not in (attrs.get("class") or ""):
                self._a = {"href": attrs["href"], "text": []}

        def handle_endtag(self, tag):
            if tag == "a" and self._a is not None:
                text = " ".join("".join(self._a["text"]).split())
                if text:
                    self.items.append([text, self._a["href"]])
                self._a = None
            if tag == "nav" and self.nav_depth:
                self.nav_depth -= 1

        def handle_data(self, data):
            if self._a is not None:
                self._a["text"].append(data)

    parser = Header()
    parser.feed(html)
    return {"toggle": parser.toggle, "nav_id": parser.nav_id, "items": parser.items}


def frozen_now(now):
    """매장 영업 상태(LocationPage.is_open)가 쓰는 지금 시각을 고정한다."""

    class Frozen(real_datetime):
        @classmethod
        def now(cls, tz=None):
            return now

    return mock.patch("bakerydemo.locations.models.datetime", Frozen)


def api_json(client, url):
    response = client.get(url)
    return {"status": response.status_code, "json": json.loads(response.content.decode("utf-8"))}


CONTACT_VALID = {
    "subject": "Hello",
    "your_name": "Tester",
    "your_email": "tester@example.com",
    "purpose": "Question",
    "body": "Where is the nearest bakery?",
}

SEARCH_QUERIES = ["bread", "anadama", "reykjavik", "nonexistentzzz"]
TAGS = ["yeast", "baking", "fire"]
MENU_PAGES = ["/", "/breads/", "/locations/", "/blog/", "/gallery/", "/contact-us/", "/about/", "/zzz/"]


def collect(client):
    """원본 출력을 뽑아 이름 → 값으로 돌려준다. 같은 함수를 기대값을 만들 때와 테스트에서 쓴다."""
    out = {}
    out["menu_home"] = read_page(client.get("/"))
    out["menu_pages_status"] = {url: client.get(url).status_code for url in MENU_PAGES}
    out["menu_nav"] = read_menu(client.get("/"))
    out["blog_list"] = read_page(client.get("/blog/"))
    out["blog_query_tag_is_ignored"] = read_page(client.get("/blog/?tag=yeast"))["text"] == out["blog_list"]["text"]
    for tag in TAGS:
        out[f"blog_tag_{tag}"] = read_page(client.get(f"/blog/tags/{tag}/"))
    out["breads_list"] = read_page(client.get("/breads/"))
    out["bread_detail_bolani"] = read_page(client.get("/breads/bolani/"))
    out["locations_list"] = read_page(client.get("/locations/"))
    with frozen_now(OPEN_NOW):
        out["location_detail_open"] = read_page(client.get("/locations/reykjavik/"))
    with frozen_now(CLOSED_NOW):
        out["location_detail_closed"] = read_page(client.get("/locations/reykjavik/"))
    for query in SEARCH_QUERIES:
        out[f"search_{query}"] = read_page(client.get("/search/", {"q": query}))
    out["contact_form"] = read_page(client.get("/contact-us/"))
    out["contact_invalid"] = read_page(client.post("/contact-us/", {}))
    FormSubmission = apps.get_model("wagtailforms", "FormSubmission")
    before = FormSubmission.objects.count()
    valid = client.post("/contact-us/", CONTACT_VALID)
    out["contact_valid"] = read_page(valid)
    out["contact_valid_new_submissions"] = FormSubmission.objects.count() - before
    out["api_pages_first"] = api_json(client, "/api/v2/pages/")
    out["api_pages_second"] = api_json(client, "/api/v2/pages/?limit=20&offset=20")
    out["api_pages_limit_error"] = api_json(client, "/api/v2/pages/?limit=50")
    out["api_page_34"] = api_json(client, "/api/v2/pages/34/")
    out["api_images"] = api_json(client, "/api/v2/images/")
    out["api_documents"] = api_json(client, "/api/v2/documents/")
    Page = apps.get_model("wagtailcore", "Page")
    Image = apps.get_model("wagtailimages", "Image")
    out["data_counts"] = {
        "pages": Page.objects.count(),
        "live_pages": Page.objects.filter(live=True).count(),
        "images": Image.objects.count(),
        "form_submissions": FormSubmission.objects.count() - out["contact_valid_new_submissions"],
    }
    out["gallery"] = read_page(client.get("/gallery/"))
    out["about"] = read_page(client.get("/about/"))
    sitemap = client.get("/sitemap.xml")
    body = sitemap.content.decode("utf-8")
    out["sitemap"] = {"status": sitemap.status_code, "entries": body.count("<loc>"), "paths": sorted(
        loc.split("/", 3)[3] if loc.count("/") >= 3 else "" for loc in
        [part.split("</loc>")[0] for part in body.split("<loc>")[1:]]
    )}
    out["error_404"] = read_page(client.get("/zzz/"))
    return out


def expected(name):
    with open(os.path.join(EXPECTED_DIR, f"{name}.json"), encoding="utf-8") as f:
        return json.load(f)


def jsonable(value):
    """기대값 파일과 같은 꼴로 맞춘다(JSON을 한 번 거친다)."""
    return json.loads(json.dumps(value, ensure_ascii=False))
