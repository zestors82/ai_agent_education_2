# 지킬 기능 체크리스트 — bakerydemo 2022 원본이 지금 내는 결과

기준은 「옳은 동작」이 아니라 「지금 동작」이다. 값은 2022년 원본(태그 `legacy-start` · 원본 가상환경 `.venv`: Python 3.10.22 · Wagtail 2.16.3 · Django 4.0.10)을 서버(8040)로 켜서 화면과 API에서 직접 읽은 것이다.
줄 하나 = 기능 하나 = 4부에서 테스트 하나. 「유저가 하는 일 → 보이는 결과」로 적는다. 요청(`notes/request.md`)의 여덟 줄에 화면을 둘러보며 찾은 줄(★ 아래 「더한 기능」)을 더했다.

## 요청의 여덟 줄

- 메뉴: 홈 `/`을 열면 「Welcome to the Wagtail Bakery!」가 보이고, 위 메뉴(Breads · Locations · Blog · Gallery · Contact Us · About)로 각 화면(`/breads/` · `/locations/` · `/blog/` · `/gallery/` · `/contact-us/` · `/about/`)에 가며 모두 응답 200이다. 좁은 화면에서 ☰ 단추를 누르면 메뉴가 열린다(화면에서 확인 — 브라우저 동작이라 테스트는 ☰ 단추와 메뉴 마크업이 있는지까지)
  - 정답 데이터셋 (입력 → 정답)
    - `/` → 200, 제목 「Welcome to the Wagtail Bakery!」
    - `/breads/` · `/locations/` · `/blog/` · `/gallery/` · `/contact-us/` · `/about/` → 모두 200
    - 없는 주소 `/zzz/` → 404
- 블로그 목록: `/blog/`를 열면 글이 최신순으로 나온다
  - 정답 데이터셋 (입력 → 정답)
    - `/blog/` → The Great Icelandic Baking Show(March 21, 2019) · Desserts with Benefits(Feb. 24) · Bread and Circuses(Feb. 14) · The Joy of (Baking) Soda(Feb. 8) · The Greatest Thing Since Sliced Bread(Feb. 2) · Tracking Wild Yeast(Jan. 12, 2019) 6건, 이 순서
    - 위쪽에 태그 단추 baking · dessert · fermentation · fire · grain · sandwich · soda · yeast
- 블로그 태그: 태그 단추를 누르면 그 태그의 글만 남는다(주소 `/blog/tags/<태그>/`)
  - 정답 데이터셋 (입력 → 정답)
    - `/blog/tags/yeast/` → 「Viewing all blog posts by yeast」 · Tracking Wild Yeast · Bread and Circuses · The Joy of (Baking) Soda 3건
    - `/blog/tags/baking/` → The Greatest Thing Since Sliced Bread 1건
    - `/blog/tags/fire/` → Bread and Circuses 1건
- 빵: `/breads/`에 빵마다 원산지(Origin)와 종류(Type)가 보인다
  - 정답 데이터셋 (입력 → 정답)
    - Bolani → Origin Afghanistan · Type Flatbread
    - Black bread → Scandinavia · Rye bread
    - Bhakri → India · Pakistan(원산지 둘) · Unleavened Flatbread
    - Appam → India (Kerala) · Sri Lanka · Varies widely
    - Arepa → South America (Northern) · Cornbread
    - 목록은 한 쪽에 Bolani부터 Anadama까지 11건(쪽 이동 「previous 1 (current) next」)
    - 빵 상세 `/breads/bolani/` → Origin Afghanistan · Type Flatbread
- 매장: `/locations/`에 매장 여섯의 주소가 보이고, 매장 상세에 영업 상태 문구와 요일별 영업시간이 보인다
  - 정답 데이터셋 (입력 → 정답)
    - `/locations/` → Akranes · Hof · Höfn · Reykjavik · Selfoss · Vik(이 순서), 각 주소와 「Map」 링크
    - `/locations/reykjavik/` → 영업 상태 문구(「This location is currently open」 또는 닫힘 문구 — 지금 시각에 따라 다르므로 시각을 고정해 확인) + 영업시간 MON 9 a.m. - 6 p.m. · TUES 9 a.m. - 8 p.m. · WED 6 a.m. - 6 p.m. · THUR 9 a.m. - 10 p.m. · FRI 9 a.m. - 6 p.m. …
- 검색: `/search/?q=`로 검색하면 맞는 글 · 빵 · 매장이 나온다
  - 정답 데이터셋 (입력 → 정답)
    - `q=bread` → 「You searched for “bread”」 · (원본만: Bread: Bagel — 원본의 id 충돌 버그, 새 판에서는 빠지기로 받음 — notes/decisions.md 6번) · Bread: Black bread · Blog post: Bread and Circuses · The Great Icelandic Baking Show · The Joy of (Baking) Soda · The Greatest Thing Since Sliced Bread
    - `q=anadama` → Bread: Anadama
    - `q=reykjavik` → Location: Reykjavik
    - `q=nonexistentzzz` → 「No results found」
- 문의: `/contact-us/`에 문의 폼(Subject · Your Name · Your Email · Purpose(Comment · Question · Feedback) · Body)이 있고, 보내면 감사 화면이 뜬다
  - 정답 데이터셋 (입력 → 정답)
    - 빈 폼으로 보냄 → 「This field is required.」 (감사 화면 아님)
    - 모든 칸을 채워 보냄 → 감사 화면(감사 문구는 4부 테스트가 원본에서 읽어 고정하고, 실제 DB에는 보내지 않는다 — 원본 DB에 문의 1건이 이미 있다)
- 외부 연동 API: `/api/v2/pages/` 응답의 항목 이름과 값이 그대로다
  - 정답 데이터셋 (입력 → 정답)
    - `/api/v2/pages/` → `meta.total_count` 30, 항목 키 `id` · `meta` · `title`, 첫 항목 id 60 `base.HomePage` 「Welcome to the Wagtail Bakery!」
    - `/api/v2/pages/?limit=20&offset=20` → 나머지 10건(id 61 `blog.BlogIndexPage` 「Blog」 …). `limit=50`은 「limit cannot be higher than 20」 메시지
    - `/api/v2/pages/34/` → 키 `id` · `meta` · `title`
    - `/api/v2/images/` → `total_count` 37, `/api/v2/documents/` → `total_count` 0
- 데이터: DB의 페이지와 이미지가 그대로다
  - 정답 데이터셋 (입력 → 정답)
    - 페이지 31개(모두 공개) · 이미지 37개 · 문의 제출 1건

## 더한 기능 (화면을 둘러보며 찾은 줄)

- 갤러리: `/gallery/`에 이미지 11개가 보이고 캡션(Breads 1~6 · Yeast · Bedouins · Ølandshvedebrød · Soda Bread · Sandwich Bread)이 있다
- 소개: `/about/`에 「Welcome to the Wagtail Demo Site!」와 StreamField 본문(목록 · 링크)이 보인다
- 사이트맵: `/sitemap.xml`이 응답 200이다(항목은 페이지 31개를 가리킨다 — 주소의 호스트는 사이트 설정 값)
- 오류 화면: 없는 주소는 404 화면(`404.html`)이다

## 원본의 버그로 보이는 것 (지킨다, 표시만 한다)

- `/blog/?tag=yeast`처럼 쿼리 문자열로 태그를 주면 필터가 되지 않고 전체 글이 나온다(태그는 `/blog/tags/<태그>/` 경로로만 동작).
- API가 내는 `html_url`의 호스트는 127.0.0.1:8000이다(요청한 8040이 아니라 사이트 설정 값).
