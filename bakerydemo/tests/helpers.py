"""기능 중심 테스트의 공통 부품 — 화면에서 유저가 보는 결과를 뽑아 기대값(tests/expected/)과 견준다.

기대값은 2022년 원본(태그 legacy-start · 원본 가상환경 .venv)이 실제로 낸 출력이다(tests/capture_expected.py가 한 번 썼다).
HTML의 세부가 아니라 유저가 보는 글 · 순서 · 링크 · 응답 코드를 뽑는다. 시각에 따라 바뀌는 값(매장 영업 상태)은 시각을 고정한다.
Wagtail 판이 달라도 불러 쓸 수 있도록 모델은 앱 라벨(wagtailcore · wagtailimages · wagtailforms)로 가져온다.
"""

import json
import os
import re
from datetime import datetime as real_datetime
from html.parser import HTMLParser
from unittest import mock

from django.apps import apps
from django.conf import settings
from django.core import mail
from django.core.management import call_command
from django.db import transaction

from tests.factories import CONTACT_VALID, make_contact_payload, unpublished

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
    mail.outbox = []
    valid = client.post("/contact-us/", CONTACT_VALID)
    out["contact_valid"] = read_page(valid)
    out["contact_mail"] = {"count": len(mail.outbox), "subjects": [m.subject for m in mail.outbox], "to": [list(m.to) for m in mail.outbox]}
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
    out.update(collect_extra(client))
    return out


def _text_of(html):
    return [" ".join(t.split()) for t in re.sub(r"<[^>]+>", "\n", re.sub(r"(?s)<(script|style|svg).*?</\1>", "", html)).split("\n") if t.strip()]


def read_header_search(response):
    """머리글 검색 폼의 보내는 곳 · 방식 · 입력 이름."""
    html = response.content.decode("utf-8")
    form = re.search(r'<form action="([^"]*)" method="([^"]*)" class="search"', html)
    field = re.search(r'<input name="([^"]*)" type="([^"]*)" placeholder="([^"]*)" aria-label="([^"]*)"', html)
    return {"action": form.group(1), "method": form.group(2), "name": field.group(1), "placeholder": field.group(3), "aria_label": field.group(4)} if form and field else None


def read_footer(response):
    html = response.content.decode("utf-8")
    start = html.find("<footer")
    end = html.find("</footer>")
    return _text_of(html[start:end]) if start != -1 and end != -1 else None


def read_breadcrumb(response):
    html = response.content.decode("utf-8")
    found = re.search(r'(?s)<nav class="breadcrumb-container".*?</nav>', html)
    return _text_of(found.group(0)) if found else None


def read_map(response):
    html = response.content.decode("utf-8")
    pos = re.search(r"lat:\s*([-\d.]+),\s*lng:\s*([-\d.]+)", html)
    return {"lat": pos.group(1), "lng": pos.group(2), "has_key": "maps.googleapis.com/maps/api/js?key=" in html} if pos else None


def _model(*labels):
    for label in labels:
        try:
            return apps.get_model(label)
        except LookupError:
            continue
    raise LookupError(labels)


def collect_extra(client):
    """체크리스트(docs/FEATURE_CHECKLIST.md)의 나머지 기능을 뽑는다. 원본이 낸 값이 기대값이다."""
    out = {}
    home = client.get("/")
    out["nav_search_form"] = read_header_search(home)
    out["footer"] = read_footer(home)
    out["breadcrumbs"] = {url: read_breadcrumb(client.get(url)) for url in ["/blog/wild-yeast/", "/breads/anadama-bread/", "/locations/hofn/"]}
    out["blog_detail_wild_yeast"] = read_page(client.get("/blog/wild-yeast/"))
    out["blog_tag_missing"] = {url: [client.get(url).status_code, client.get(url).get("Location")] for url in ["/blog/tags/zzz/", "/blog/tags/"]}
    out["bread_detail_anadama"] = read_page(client.get("/breads/anadama-bread/"))
    out["breads_page_two"] = read_page(client.get("/breads/?page=2"))
    out["breads_page_far"] = client.get("/breads/?page=99").status_code
    with frozen_now(OPEN_NOW):
        out["location_detail_hofn"] = read_page(client.get("/locations/hofn/"))
        out["location_detail_london"] = read_page(client.get("/locations/london/"))
        out["location_map_reykjavik"] = read_map(client.get("/locations/reykjavik/"))
    boundaries = {}
    for label, clock in [("05:59", (5, 59)), ("06:00", (6, 0)), ("12:00", (12, 0)), ("18:00", (18, 0)), ("18:01", (18, 1))]:
        with frozen_now(real_datetime(2026, 12, 2, *clock)):  # 수요일
            text = " ".join(read_page(client.get("/locations/reykjavik/"))["text"])
        boundaries[label] = "This location is currently open" in text
    out["location_hours_boundaries"] = boundaries
    with frozen_now(real_datetime(2026, 12, 6, 10, 0)):  # 일요일: Reykjavik은 휴무가 아니라 시간표대로
        out["location_sunday_reykjavik"] = " ".join(read_page(client.get("/locations/reykjavik/"))["text"]).count("This location is currently open")
    out["search_no_query"] = read_page(client.get("/search/"))
    out["search_empty_query"] = read_page(client.get("/search/", {"q": ""}))
    out["search_page_far"] = read_page(client.get("/search/", {"q": "bread", "page": 99}))
    Query = _model("wagtailsearchpromotions.Query", "wagtailsearch.Query")
    Hits = _model("wagtailsearchpromotions.QueryDailyHits", "wagtailsearch.QueryDailyHits")
    before_q, before_h = Query.objects.count(), Hits.objects.count()
    client.get("/search/", {"q": "zebra"})
    out["search_hit_recorded"] = {"new_queries": Query.objects.count() - before_q, "new_daily_hits": Hits.objects.count() - before_h,
                                  "zebra_hits": sum(Hits.objects.filter(query__query_string="zebra").values_list("hits", flat=True))}
    FormSubmission = apps.get_model("wagtailforms", "FormSubmission")
    before = FormSubmission.objects.count()
    bad = client.post("/contact-us/", make_contact_payload(your_email="not-an-email"))
    part = client.post("/contact-us/", {"subject": "x"})
    out["contact_bad_email"] = {"status": bad.status_code, "errors": [t for t in read_page(bad)["text"] if "valid" in t.lower() or "required" in t.lower()], "new_submissions": FormSubmission.objects.count() - before}
    out["contact_partial"] = {"status": part.status_code, "errors": [t for t in read_page(part)["text"] if "valid" in t.lower() or "required" in t.lower()], "new_submissions": FormSubmission.objects.count() - before}
    out["api_type_filter"] = api_json(client, "/api/v2/pages/?type=blog.BlogPage&fields=title")["json"]["meta"]
    out["api_missing_id"] = api_json(client, "/api/v2/pages/9999/")
    out["api_offset_far"] = api_json(client, "/api/v2/pages/?limit=20&offset=40")
    counts = {}
    for label in ["breads.BreadPage", "blog.BlogPage", "locations.LocationPage", "locations.LocationOperatingHours", "base.People", "taggit.Tag", "auth.User"]:
        counts[label] = apps.get_model(label).objects.count()
    out["data_records"] = counts
    out["search_index_entries"] = apps.get_model("wagtailsearch.IndexEntry").objects.count()
    with unpublished("wild-yeast"):
        listing = read_page(client.get("/blog/"))["text"]
        sitemap = client.get("/sitemap.xml").content.decode("utf-8")
        out["unpublished_effects"] = {
            "in_blog_list": "Tracking Wild Yeast" in listing,
            "detail_status": client.get("/blog/wild-yeast/").status_code,
            "api_total": api_json(client, "/api/v2/pages/")["json"]["meta"]["total_count"],
            "sitemap_entries": sitemap.count("<loc>"),
            "search_yeast_blog": "Tracking Wild Yeast" in read_page(client.get("/search/", {"q": "yeast"}))["text"],
        }
    out["error_404_urls"] = {url: [client.get(url).status_code, "Page not found" in " ".join(read_page(client.get(url))["text"])] for url in ["/zzz/", "/breadz/", "/breads/zzz/"]}
    return out


def expected(name):
    with open(os.path.join(EXPECTED_DIR, f"{name}.json"), encoding="utf-8") as f:
        return json.load(f)


def jsonable(value):
    """기대값 파일과 같은 꼴로 맞춘다(JSON을 한 번 거친다)."""
    return json.loads(json.dumps(value, ensure_ascii=False))
