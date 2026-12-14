# 워크플로우 단계별 참고 공식 docs & MCP

조사일 2026-12-14. 표기: **[확인]** = 이 조사에서 실제로 열어 내용을 읽은 URL. **[일부]** = 열었으나 긴 쪽의 앞부분만 읽음. **[미확인]** = 열지 못했거나 열지 않음.
이 저장소의 사실은 `notes/gap.md`(P · C · F · D) · `notes/decisions.md`(1~8번) · `notes/keep.md` · `harness/CONTRACT.md`에서 가져왔다. 「추측」은 문서와 저장소를 잇는 내 판단이다.

## 먼저 알아 둘 세 가지 (문서가 이 저장소의 기록과 맞부딪히는 곳)

- 공식 업그레이드 문서는 「기능 릴리스 하나씩 올려라」라고 한다 [확인 · 아래 ⑥ 1번]. `notes/gap.md` P1 · `CLAUDE.md`는 「하나씩 올릴 수 없다」고 적었다. 지원 표(아래 ⑥ 2번)를 보면 2.16→3.0→4.0→4.1 LTS는 Django 4.0을 공유하고 Python 3.10도 되는 구간이라, 적어도 앞 구간은 단계로 나눌 수 있었다(추측). 이미 올린 뒤라 되돌릴 일은 아니고, 「한 번에 올린 대가」를 아래 ⑥에서 decisions 7 · 8번과 잇는다.
- Wagtail 8.1은 활성 지원이 2027-02-02, 보안 지원이 2027-05-04에 끝난다. 8.3 LTS(2027-05-04 예정, 번호는 잠정)가 따로 있다 [확인: Release-schedule].
- `bakerydemo/settings/base.py:151`에 `USE_L10N = True`가 남아 있다. Django 5.0에서 이 설정이 제거됐다 [확인: Django 5.0 노트]. `production.py:92 · 101 · 110`의 `STATICFILES_STORAGE` · `DEFAULT_FILE_STORAGE`는 5.1에서 제거됐다 [확인: Django 5.1 노트]. 범위 밖(production)이지만 알아 둘 일이다.

---

## ① 체크리스트 설계 (무엇을 지킬 기능으로 올릴까)

**참고 공식 docs & MCP:** A. Wagtail 8.1 릴리스 노트 · B. Wagtail 8.0 릴리스 노트 · C. Django 6.0 릴리스 노트 · D. 지원 표(Upgrading Wagtail)

- **A. https://docs.wagtail.org/en/stable/releases/8.1.html [확인]** — Upgrade considerations에 「Sitemaps include pages from all locales」 · 「ajax_template 페이지는 `X-Requested-With`로 달라짐」이 있다. `keep.md` 「더한 기능」의 사이트맵(항목이 페이지 31개)이 정확히 이 변경의 영향권이라 체크리스트에 「locale이 둘 이상일 때의 사이트맵」을 더할 근거가 된다.
- **B. https://docs.wagtail.org/en/stable/releases/8.0.html [확인]** — 6.4~7.3에서 deprecated였던 것이 8.0에서 한꺼번에 제거됐고, `WAGTAILSEARCH_BACKENDS`의 `INDEX`가 `INDEX_PREFIX`로 바뀌었다. 「검색」 기능 줄(`keep.md`)을 만들 때 설정 항목까지 같이 볼 이유다.
- **C. https://docs.djangoproject.com/en/6.0/releases/6.0/ [확인]** — `DEFAULT_AUTO_FIELD` 기본값이 `BigAutoField`로 바뀌었다. `gap.md` C8(`AutoField` 명시)이 이 변경과 직접 이어지므로 「데이터」 줄에 pk 타입이 안 바뀌었는지를 넣을 만하다. Python 3.12 미만 지원도 여기서 끊긴다.
- **D. https://docs.wagtail.org/en/stable/releases/upgrading.html [확인]** — 「Compatible Django / Python versions」 표에서 8.1 = Django 5.2 · 6.0 · 6.1, Python 3.11~3.15. `CONTRACT.md` 1절의 목표 판 줄을 이 표로 맞춰 쓴다.

**MCP:** 필요 없다. 체크리스트는 원본 서버를 직접 눈으로 읽어 만든 것이라(`keep.md` 머리말) 문서 조회 MCP가 대신할 수 없다.

## ② 테스트 구축 기준 설계 (어떤 기준으로 테스트를 짤까)

**참고 공식 docs & MCP:** A. Wagtail 테스트 문서 · B. Django 「Writing and running tests」 · C. Python unittest(subTest)

- **A. https://docs.wagtail.org/en/stable/advanced_topics/testing.html [확인]** — `WagtailPageTestCase`의 `assertPageIsRoutable` · `assertPageIsRenderable`과 「페이지 트리를 테스트 안에서 만드는 법」 · 「fixtures는 `dumpdata --natural-foreign`」을 설명한다. `keep.md`의 「메뉴(모든 화면 200)」 기준을 이 단정문으로 쓸지, 원본 기대값(`tests/expected/`) 비교로 쓸지 기준에 적는다.
- **B. https://docs.djangoproject.com/en/6.1/topics/testing/overview/ [확인]** — 테스트는 별도 빈 DB에서 `DEBUG=False`로 돈다. `real_db_check.py`가 `DEBUG=True`라 404 화면이 달랐던 일(`report.md`)과 같은 원리라, 「테스트 DB와 실제 DB는 다른 기준」을 기준에 적을 근거다. `-Wa` · `--shuffle` · `--parallel` 안내도 여기 있다.
- **C. https://docs.python.org/3/library/unittest.html [확인]** — `subTest()`로 정답 데이터셋 한 줄(`/blog/tags/yeast/` · `baking/` · `fire/`)을 한 테스트 안에서 반복하고, 실패한 입력만 따로 보인다. `keep.md`의 「입력 → 정답」 줄 수만큼 테스트를 늘리지 않는 기준을 세울 수 있다.

**MCP:** 필요 없다.

## ③ 실제 테스트 구축 (테스트 코드 쓰기)

**참고 공식 docs & MCP:** A. Django 「Testing tools」 · B. Wagtail 테스트 문서(Creating Page objects · Fixtures) · C. Playwright MCP(선택)

- **A. https://docs.djangoproject.com/en/6.1/topics/testing/tools/ [일부 — 뒤 13,000자 못 읽음]** — `TestCase.setUpTestData`(클래스당 한 번 데이터 생성), `override_settings`, `assertNumQueries`. 영업 상태 문구(`is_open`)가 시각에 기댄다는 위험(`gap.md` 5절)은 `override_settings`가 아니라 시각 고정으로 풀어야 한다. Django 문서에서 시각 고정은 확인하지 못했다(**미확인**).
- **B. https://docs.wagtail.org/en/stable/advanced_topics/testing.html [확인]** — fixture 만들기 · 손으로 고치기 · treebeard 필드 채우기 절이 있다. decisions 5번(fixture의 모델 이름과 `locale` 필드를 새 스키마에 맞춤)이 이 문서 영역의 일이라, 새 fixture를 쓸 때 근거로 삼는다.
- **C. https://github.com/microsoft/playwright-mcp [확인]** — 접근성 트리(snapshot)로 페이지를 읽고 클릭한다. `keep.md` 「메뉴」의 ☰ 단추는 테스트가 마크업까지만 확인하고 열림은 눈으로 확인했다(`report.md`). 이 한 칸만 자동화할 수 있다. 다만 Django 테스트 러너 밖의 도구라 baseline에 넣을지는 사람이 정한다.

**MCP:** 아래 「MCP 한눈에」의 Playwright. 이 환경에는 내장 브라우저 도구(`mcp__Claude_Browser__*`)가 이미 있어 같은 확인을 설치 없이 할 수 있다.

## ④ 체크리스트 기반 기능–코드–테스트 매핑

**참고 공식 docs & MCP:** A. Wagtail 검색 문서 · B. django-modelsearch · C. wagtail-modeladmin 설치 문서 · D. django-taggit 변경 기록 · E. django-modelcluster

- **A. https://docs.wagtail.org/en/stable/topics/search/index.html [확인] · https://docs.wagtail.org/en/stable/topics/search/backends.html [확인]** — DB 백엔드는 FTS5/PostgreSQL FTS를 쓰고, Wagtail 검색은 ModelSearch 라이브러리 위에서 돈다. 「검색 → `search/views.py` → `test_search_*`」 줄(C5 · D2)을 이을 때, `WAGTAILSEARCH_BACKENDS`(`settings/base.py:178`)를 코드 쪽 연결점으로 적는다.
- **B. https://django-modelsearch.readthedocs.io/en/latest/index.html [확인]** — 색인 재생성 명령이 `rebuild_modelsearch_index`다. decisions 6번(원본의 id 충돌로 Bagel이 걸림)의 새 판 쪽 원인을 추적할 때 색인 구조를 읽을 문서다. (저장소 `wagtail/wagtail-modelsearch`는 404였고 실제 저장소 이름은 `wagtail/django-modelsearch`라고 검색 결과에 나왔으나 그 GitHub 페이지는 열지 않았다 — **미확인**.)
- **C. https://wagtail-modeladmin.readthedocs.io/en/latest/installation.html [확인]** — `INSTALLED_APPS`의 `wagtail.contrib.modeladmin`을 `wagtail_modeladmin`으로, import를 `wagtail_modeladmin.options`로 바꾼다. 이 저장소의 C4 · `base/wagtail_hooks.py` 매핑의 정답지다(decisions 3번이 이 방식).
- **D. https://django-taggit.readthedocs.io/en/latest/changelog.html [확인]** — 6.0.0에서 태그 항목 기본 정렬이 pk순으로 바뀌었다. 「블로그 태그」 기능(`/blog/tags/<태그>/`)이 영향권이라 이 변경을 매핑표의 「블로그 태그 → `ClusterTaggableManager` → 테스트」 줄에 적는다. 7.0.0(2026-11-02)은 Django 5.2+만 지원한다.
- **E. https://github.com/wagtail/django-modelcluster [확인]** — `ParentalKey` · `ParentalManyToManyField` · `ClusterableModel` 설명. 「빵의 원산지 · 종류(`ParentalManyToManyField`)」 줄(`gap.md` 5절)을 코드와 잇는 정의다. 호환 표 · 변경 기록은 이 페이지에 없었다(**미확인**).

**MCP:** 필요 없다(코드 검색은 Grep으로 충분).

## ⑤ 하네스 구축 완료 점검 (구멍이 없나)

**참고 공식 docs & MCP:** A. Django 「Writing and running tests」(`-Wa` · `--shuffle`) · B. Python 3.12 What's New · C. Claude Code 권한 문서(미확인)

- **A. https://docs.djangoproject.com/en/6.1/topics/testing/overview/ [확인]** — `--shuffle` · `--reverse`로 테스트의 순서 의존을 잡고, 종료 코드는 실패 1 · 통과 0이다. `CONTRACT.md` 3절의 「기능」 행에 `-Wa`와 `--shuffle` 실행을 더하면 「테스트가 순서나 숨은 경고에 기대는지」를 점검할 수 있다(`report.md`는 `-Wa`만 했다).
- **B. https://docs.python.org/3.12/whatsnew/3.12.html [일부 — 앞 100,000자만]** — `venv`가 `setuptools`를 깔지 않으므로 `distutils` · `pkg_resources` · `imp`를 쓰던 패키지가 깨진다. `gap.md` P7(`setuptools==81.0.0`)과 decisions 2번(`wagtailfontawesome`가 `pkg_resources`에 기댐)이 정확히 이 변경의 결과다. 하네스 점검에 「새 가상환경에서 `pip check` + import 스모크」를 둘 근거다.
- **C. Claude Code 권한 설정 문서 — 미확인.** 이번에 열지 않았다. `CONTRACT.md` 5절의 구멍 점검(deny 목록)은 문서가 아니라 규칙을 읽은 「추측」이라고 이미 적혀 있다.

**MCP:** 필요 없다. 완료 판정은 `CONTRACT.md` 3절의 명령 출력이 기준이다.

## ⑥ 안전한 이관을 위한 단계별 수정 워크플로우 (의존성 → 코드 → 마이그레이션 → 데이터)

**참고 공식 docs & MCP:** A. Upgrading Wagtail · B. Wagtail 3.0 · 4.0 · 5.0 · 6.0 릴리스 노트 · C. Django 5.0 · 5.1 · 5.2 · 6.0 · 6.1 노트 · D. Django 업그레이드 가이드

- **A-1. https://docs.wagtail.org/en/stable/releases/upgrading.html [확인]** — 순서: 지금 판의 deprecation 경고 해결 → 릴리스 노트 읽기 → **DB 백업** → requirements 올리고 `makemigrations` · `migrate` → 코드 수정 → 테스트 → 기능 릴리스마다 반복. 이 저장소는 백업(`..\bakerydemodb.before`)과 `-Wa`는 했지만 「한 릴리스씩」은 하지 않았다. 그 결과가 아래 7 · 8번이다.
- **A-2. 같은 페이지의 호환 표 [확인]** — 2.16 = Django 3.2 · 4.0 / Python 3.7~3.10. 3.0 = 3.2 · 4.0 / 3.7~3.10. 4.1 LTS = 3.2 · 4.0 · 4.1 / 3.7~3.11. 5.2 LTS = 3.2~5.0 / 3.8~3.12. 6.3 LTS = 4.2~5.2 / 3.9~3.13. 7.4 LTS = 5.2 · 6.0 / 3.10~3.14. 8.1 = 5.2~6.1 / 3.11~3.15. 중간 정차 후보(예: 4.1 LTS → 5.2 LTS → 7.4 LTS)를 고를 때의 근거표다(어디에 정차할지는 추측).
- **B-1. https://docs.wagtail.org/en/stable/releases/3.0.html [확인]** — `wagtail.core` → `wagtail`, `edit_handlers` → `panels`, `StreamField(use_json_field=True)` 추가. `gap.md` C1 · C2 · C3의 출처다. 3.0에서 StreamField를 JSON으로 바꾸는 쪽이 데이터 이관의 시작점이다.
- **B-2. https://docs.wagtail.org/en/stable/releases/4.0.html [확인]** — `PageRevision` → `Revision`. decisions 7번(`add_pagerevision` → `add_revision` 권한 이름 충돌로 `migrate` 중단)의 원인이 이 변경이다. 4.0 단계에서 올렸다면 충돌이 작은 단위에서 났을 것이다(추측).
- **B-3. https://docs.wagtail.org/en/stable/releases/5.0.html [확인]** — `wagtailsearch.Query`가 `wagtail.contrib.search_promotions`로 옮겨졌고, 기존 일별 조회 기록은 `./manage.py copy_daily_hits_from_wagtailsearch`로 옮긴다. decisions 8번(검색어 통계 테이블이 사라짐, 7건 중 3건만 복원)은 이 명령을 5.0 단계에서 못 돌려서 생긴 손실이다. `gap.md`에 적지 못했던 「지워지는 데이터」가 이 문서에 있다(5.0 노트 → 6.0 노트의 순서 확인은 6.0 쪽 검색 항목에서 「Query 모델 이동」까지만 확인).
- **B-4. https://docs.wagtail.org/en/stable/releases/6.0.html [확인]** — `wagtail.contrib.modeladmin` 제거(→ `wagtail-modeladmin`), `use_json_field`는 6.0부터 불필요(효과 없음). C4와 `use_json_field` 여부가 갈린다 — 이 저장소가 마이그레이션에서 어떻게 처리했는지는 이번에 확인하지 않았다.
- **B-5. https://docs.wagtail.org/en/stable/releases/7.0.html [확인] · https://docs.wagtail.org/en/stable/releases/8.0.html [확인]** — 7.0: 6.x 중 deprecated 제거 · `TAG_LIMIT` 이름 변경. 8.0: 6.4~7.3의 것 제거 · `INDEX_PREFIX`. 코드 수정 단계에서 `-Wa`로 얻은 경고를 이 두 문서와 대조한다.
- **C-1. https://docs.djangoproject.com/en/6.1/releases/5.0/ [확인]** — `USE_L10N` 제거 · `USE_TZ` 기본값이 True로 · 사이트맵 기본 프로토콜이 `https`로(`keep.md` 사이트맵 기능의 주소 호스트와 관련). 4.2를 먼저 거치라는 안내가 있다.
- **C-2. https://docs.djangoproject.com/en/6.1/releases/5.1/ [확인]** — `index_together` · `DEFAULT_FILE_STORAGE` · `STATICFILES_STORAGE` 제거. `settings/production.py`가 걸린다(범위 밖).
- **C-3. https://docs.djangoproject.com/en/6.1/releases/5.2/ [확인] · https://docs.djangoproject.com/en/6.0/releases/6.0/ [확인] · https://docs.djangoproject.com/en/6.1/releases/6.1/ [확인]** — 이 저장소에 걸릴 만한 것: 6.0의 `DEFAULT_AUTO_FIELD` 기본값과 JSON 직렬화 끝 줄바꿈(`dumpdata`로 fixture를 만들 때 diff에 보임), 6.1의 SQLite 최소 3.37.0(`db.sqlite3`를 쓰는 환경이라면 확인할 점).
- **D. https://docs.djangoproject.com/en/6.1/howto/upgrade-version/ [확인]** — 「한 번에 한 버전」 · 최신 패치 · 의존성 먼저 · 새 가상환경 · 캐시 삭제. Wagtail 문서와 같은 방향이다. 이 챌린지의 「한 번에」 선택이 문서의 권고와 다르다는 점을 결정 기록에 남길 근거다.

**MCP:** `git` 계열은 이미 허용된 `git diff · log · show`로 충분해서 설치가 필요 없다. 문서 조회 MCP(Context7)는 선택이다 — 아래 참고.

## ⑦ 코드 리뷰 설계 (고친 코드를 무엇으로 볼까)

**참고 공식 docs & MCP:** A. 릴리스 노트의 Upgrade considerations(제거 목록) · B. Django deprecation timeline · C. Python 3.12 What's New

- **A. 8.0 · 7.0 · 6.0 노트(⑥ B-4 · B-5와 같은 URL) [확인]** — 리뷰 질문을 「옛 이름이 남았나(`wagtail.core` grep 0건, `CONTRACT`의 문제 2 완료 상태)」에 그치지 않고 「제거된 설정 이름이 남았나」(`INDEX`, `TAG_LIMIT`)까지 늘린다.
- **B. https://docs.djangoproject.com/en/6.1/internals/deprecation/ [확인]** — 6.0 · 6.1에서 제거된 것과 2028년 제거 예정(`EMAIL_*` 설정, `select_related()` 인자 없음, 이중 점 템플릿 조회 등)이 나온다. 리뷰에서 「지금 동작하지만 곧 깨질 코드」를 따로 표시할 기준으로 쓴다. 이 저장소 코드에 실제로 걸리는지는 확인하지 않았다(**추측 아님: 미확인**).
- **C. https://docs.python.org/3.12/whatsnew/3.12.html [일부]** — `datetime.utcnow()` deprecation · 잘못된 이스케이프 시퀀스가 `SyntaxWarning`. 리뷰어가 정규식 · 날짜 코드에서 볼 곳이다. 이 저장소의 해당 사용 여부는 확인하지 않았다(미확인; `gap.md` C10은 Django 쪽 옛 API만 찾았다).

**MCP:** 필요 없다. 리뷰는 `review-diff` 스킬(`CLAUDE.md`)이 이미 맡는다.

---

## MCP 한눈에 (설치하지 않고 근거로만 판단)

| MCP | 확인한 근거 | 쓸 단계 | 설치 필요 | 효용 판단 |
|---|---|---|---|---|
| Context7 (`upstash/context7`, MIT) | GitHub README [확인]: 도구 `resolve-library-id` · `query-docs`, 서버 `https://mcp.context7.com/mcp`, API 키는 권장(무료 키로 한도 상향). 서버 소스만 공개이고 백엔드는 비공개. 이 저장소 라이브러리(wagtail · django-taggit 등)가 인덱스에 있는지는 **미확인** | ③ ⑥ | 필요 | 보통. 릴리스 노트의 「Upgrade considerations」는 URL을 정확히 알고 있어 WebFetch로 충분하다. 코드 작성 중 API 이름을 즉석에서 찾을 때만 값어치가 있다 |
| Playwright MCP (`microsoft/playwright-mcp`) | README [확인]: `claude mcp add playwright npx @playwright/mcp@latest`, Node 20+, 접근성 트리 방식 | ③ (☰ 메뉴 열림 확인) | 필요 | 좁은 범위로 높음. 단, 이 환경의 내장 브라우저(`mcp__Claude_Browser__*`)가 같은 일을 하므로 새로 설치할 이유는 적다 |
| Git MCP (`modelcontextprotocol/servers`의 `src/git`) | README [확인]: `uvx mcp-server-git`. 같은 저장소의 GitHub MCP는 archived 목록에 있다 | ⑥ ⑦ | 필요 | 낮음. `git diff · log · show`가 이미 허용돼 있다(`CONTRACT.md`) |
| Fetch MCP (같은 저장소 `src/fetch`) | 목록에 활성으로 있음 [확인] | ① ⑥ | 필요 | 낮음. 이 세션에는 WebFetch가 이미 있다 |
| MCP 레지스트리 검색 | `search_mcp_registry`(documentation · playwright · github 등)가 「Claude Docs」 하나만 돌려줌 [확인] | — | — | 레지스트리에는 이 용도에 맞는 커넥터가 없었다. 위 항목은 GitHub 공식 저장소 기준이다 |

## 적용 매핑표 (CLAUDE.md로 옮길 용)

| 단계 | 참조 URL | 한 줄 핵심 |
|---|---|---|
| ① 체크리스트 설계 | https://docs.wagtail.org/en/stable/releases/8.1.html · https://docs.wagtail.org/en/stable/releases/8.0.html · https://docs.djangoproject.com/en/6.0/releases/6.0/ | 릴리스 노트 Upgrade considerations에 나온 동작 변경(사이트맵 locale · `DEFAULT_AUTO_FIELD` · `INDEX_PREFIX`)이 닿는 기능을 지킬 기능 줄에 넣는다 |
| ② 테스트 구축 기준 설계 | https://docs.wagtail.org/en/stable/advanced_topics/testing.html · https://docs.djangoproject.com/en/6.1/topics/testing/overview/ · https://docs.python.org/3/library/unittest.html | 테스트 DB(`DEBUG=False`)와 실제 DB는 다른 기준이고, 정답 데이터셋 줄은 `subTest`로 한 테스트에 묶는다 |
| ③ 실제 테스트 구축 | https://docs.djangoproject.com/en/6.1/topics/testing/tools/ · https://docs.wagtail.org/en/stable/advanced_topics/testing.html | `setUpTestData` · `WagtailPageTestCase` 단정문 · `dumpdata --natural-foreign` fixture. 시각 고정은 별도 처리 |
| ④ 기능–코드–테스트 매핑 | https://docs.wagtail.org/en/stable/topics/search/backends.html · https://django-modelsearch.readthedocs.io/en/latest/index.html · https://wagtail-modeladmin.readthedocs.io/en/latest/installation.html · https://django-taggit.readthedocs.io/en/latest/changelog.html · https://github.com/wagtail/django-modelcluster | 기능마다 그 기능을 받치는 패키지의 변경 기록을 달아 「어느 기능이 어느 코드와 테스트에 걸리나」를 적는다 |
| ⑤ 하네스 완료 점검 | https://docs.djangoproject.com/en/6.1/topics/testing/overview/ · https://docs.python.org/3.12/whatsnew/3.12.html | `-Wa` · `--shuffle`로 숨은 경고와 순서 의존을 잡고, `venv`에 `setuptools`가 없는 점으로 import 스모크를 둔다 |
| ⑥ 단계별 수정 워크플로우 | https://docs.wagtail.org/en/stable/releases/upgrading.html · https://docs.wagtail.org/en/stable/releases/3.0.html · …/4.0.html · …/5.0.html · …/6.0.html · https://docs.djangoproject.com/en/6.1/howto/upgrade-version/ · https://docs.djangoproject.com/en/6.1/releases/5.0/ | 경고 해결 → 백업 → 올림 → 코드 → 마이그레이션 → 테스트를 릴리스마다 반복한다. 5.0의 `copy_daily_hits_from_wagtailsearch`와 4.0의 `PageRevision`→`Revision`을 해당 단계에서 챙긴다 |
| ⑦ 코드 리뷰 설계 | https://docs.djangoproject.com/en/6.1/internals/deprecation/ · https://docs.wagtail.org/en/stable/releases/8.0.html | 옛 이름 grep에 더해 「제거된 설정 이름」과 「곧 제거될 사용」을 리뷰 질문에 넣는다 |

## 적용 판단 전에 알아 둘 점

- **설치가 필요 없는 것:** 위 URL 전부(WebFetch로 읽는다), Git 조회(이미 허용). 이 세션에는 내장 브라우저 도구가 있어 ☰ 메뉴 확인도 설치 없이 된다.
- **설치가 필요한 것:** Context7(API 키 권장, 외부 서비스에 질의가 나감) · Playwright MCP(Node 20+) · Git MCP(`uvx`) · Fetch MCP. 설치는 `CLAUDE.md`의 「설치는 사람에게 묻는다」 규칙에 걸린다.
- **비용 · 노이즈:** MCP는 서버마다 도구 설명이 컨텍스트에 늘 올라간다. 이번 일은 URL이 정해져 있어 MCP의 이득이 작다. 처음에는 「URL을 CLAUDE.md에 적고 WebFetch로 읽는다」로 시작하고, 반복해서 API 이름을 찾는 일이 생기면 Context7을 더하는 편이 노이즈가 적다(추측).
- **문서는 움직인다:** `stable` 주소는 최신판을 가리킨다(조사 시점 8.1~8.x). 단계 문서는 `…/releases/<버전>.html`처럼 버전을 고정한 주소로 적어야 나중에 내용이 바뀌지 않는다. 노트의 날짜(8.1 = 2026-11-02, Django 6.1 = 2026-08-05)는 페이지에 적힌 값이다.
- **열지 못한 것(미확인):** Wagtail 4.1~4.2 · 5.1~5.2 · 6.1~6.4 · 7.1~7.4 노트(중간 정차를 고르면 열어야 함) · Django 4.1 · 4.2 노트 · Wagtail 지원 표의 각주 의미 외의 세부 · Python 3.12 What's New의 뒤 106,000자 · Django Testing tools의 뒤 13,000자 · `wagtail/django-modelsearch` GitHub 페이지 · mcp.context7.com 실제 응답 · Claude Code 권한 문서.
