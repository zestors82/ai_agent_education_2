"""ID 검사 — docs/FEATURE_MAP.md · docs/FEATURE_CHECKLIST.md · 테스트가 CLAUDE.md 「이름 규칙」의 ID 규칙을 지키는지 본다.

형식 · 중복 · 누락 · 끊어진 참조를 자동으로 검사한다. 테스트 ID가 여러 기능 행에 나오는 것은 다대다 매핑이라 허용한다
(그 테스트 ID의 「주인」 행은 도메인 · 번호가 같은 기능 행이다).
"""

import re
from pathlib import Path

from django.test import SimpleTestCase

BASE = Path(__file__).resolve().parents[1]
MAP_FILE = BASE / "docs" / "FEATURE_MAP.md"
CHECKLIST = BASE / "docs" / "FEATURE_CHECKLIST.md"
CASES = BASE / "tests" / "cases"
DOMAINS = ("NAV", "PAGE", "BLOG", "BREAD", "LOCATION", "SEARCH", "CONTACT", "API", "DATA")
TYPES = ("FUNC", "REG", "INT", "PERF")
FEATURE_ID = re.compile(r"^F-(" + "|".join(DOMAINS) + r")-(\d{3})$")
TEST_ID = re.compile(r"^T-(" + "|".join(DOMAINS) + r")-(\d{3})-(" + "|".join(TYPES) + r")-(\d{3})$")


def read_map():
    rows = []
    for line in MAP_FILE.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 5 or not cells[0].startswith("F-"):
            continue
        tests = []
        for part in filter(None, (p.strip() for p in cells[3].split(";"))):
            ident, _, names = part.partition("→")
            tests.append((ident.strip(), [n.strip() for n in names.split("·") if n.strip()]))
        rows.append({"feature": cells[0], "code": [c.strip() for c in cells[2].split("·") if c.strip()], "tests": tests})
    return rows


def defined_tests():
    found = {}
    for file in sorted(CASES.glob("*.py")):
        for name in re.findall(r"^\s*def (test_\w+)\(", file.read_text(encoding="utf-8"), re.M):
            found[name] = file.name
    return found


def comment_ids():
    """테스트 위 주석(`# F-… · T-… — …`)에 적힌 (기능 ID들, 테스트 ID들, 아래 메서드 이름)."""
    found = []
    for file in sorted(CASES.glob("*.py")):
        lines = file.read_text(encoding="utf-8").splitlines()
        for i, line in enumerate(lines):
            if line.strip().startswith("# F-"):
                method = next((re.match(r"\s*def (test_\w+)", l).group(1) for l in lines[i + 1:i + 4] if re.match(r"\s*def (test_\w+)", l)), None)
                found.append((re.findall(r"F-[A-Z]+-\d{3}", line), re.findall(r"T-[A-Z]+-\d{3}-[A-Z]+-\d{3}", line), method, file.name))
    return found


class IdRuleTest(SimpleTestCase):
    def setUp(self):
        self.rows = read_map()

    # ID 형식: 기능 ID · 테스트 ID가 규칙의 꼴이다
    def test_ids_format(self):
        bad = [r["feature"] for r in self.rows if not FEATURE_ID.match(r["feature"])]
        bad += [tid for r in self.rows for tid, _ in r["tests"] if not TEST_ID.match(tid)]
        self.assertEqual(bad, [], f"형식이 다른 ID: {bad}")

    # ID 중복: 기능 ID는 한 행에만, 테스트 ID는 이름이 같은 한 가지 뜻
    def test_ids_unique(self):
        features = [r["feature"] for r in self.rows]
        dup = sorted({f for f in features if features.count(f) > 1})
        self.assertEqual(dup, [], f"겹친 기능 ID: {dup}")
        names = {}
        for r in self.rows:
            for tid, tests in r["tests"]:
                if tid in names and names[tid] != tests:
                    dup.append(tid)
                names[tid] = tests
        self.assertEqual(dup, [], f"테스트 ID가 행마다 다른 테스트를 가리킨다: {dup}")

    # ID 누락: 체크리스트의 기능이 매핑에 모두 있고, 기능마다 테스트가 있고, 테스트 ID의 주인 행이 있다
    def test_ids_complete(self):
        checklist = set(re.findall(r"^\| (F-[A-Z]+-\d{3}) \|", CHECKLIST.read_text(encoding="utf-8"), re.M))
        mapped = {r["feature"] for r in self.rows}
        self.assertEqual(sorted(checklist - mapped), [], "체크리스트에는 있는데 매핑에 없는 기능")
        self.assertEqual(sorted(mapped - checklist), [], "매핑에는 있는데 체크리스트에 없는 기능")
        self.assertEqual([r["feature"] for r in self.rows if not r["tests"]], [], "테스트가 없는 기능")
        self.assertEqual([r["feature"] for r in self.rows if not r["code"]], [], "코드 칸이 빈 기능")
        owners = {r["feature"][2:] for r in self.rows}  # "NAV-001"
        orphans = [tid for r in self.rows for tid, _ in r["tests"] if tid[2:].rsplit("-", 2)[0] not in owners]
        self.assertEqual(orphans, [], f"주인 행이 없는 테스트 ID: {orphans}")

    # 끊어진 참조: 매핑의 테스트 이름이 코드에 있고, 코드 칸의 파일이 있고, 테스트 주석의 ID가 매핑에 있다
    def test_ids_references(self):
        defined = defined_tests()
        missing_tests = [f"{r['feature']}: {n}" for r in self.rows for _, names in r["tests"] for n in names if n not in defined]
        self.assertEqual(missing_tests, [], f"매핑의 테스트가 코드에 없다(끊어진 참조): {missing_tests}")
        missing_files = []
        for r in self.rows:
            for code in r["code"]:
                path = code.split(":")[0]
                if not (BASE / path).exists():
                    missing_files.append(f"{r['feature']}: {path}")
        self.assertEqual(missing_files, [], f"매핑의 코드 파일이 없다(끊어진 참조): {missing_files}")
        mapped_ids = {tid for r in self.rows for tid, _ in r["tests"]}
        mapped_names = {n for r in self.rows for _, names in r["tests"] for n in names}
        stale = []
        for features, tests, method, file in comment_ids():
            for tid in tests:
                if tid not in mapped_ids:
                    stale.append(f"{file}: 주석의 {tid}가 매핑에 없다")
            if method and method not in mapped_names:
                stale.append(f"{file}: {method}가 매핑의 테스트 칸에 없다")
        self.assertEqual(stale, [], f"테스트 주석과 매핑이 어긋난다: {stale}")
