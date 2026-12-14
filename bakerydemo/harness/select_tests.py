r"""영향 범위 테스트 선별 — 바뀐 파일 → docs/FEATURE_MAP.md → 돌릴 테스트.

    .\.venv312\Scripts\python.exe harness\select_tests.py                 # 작업 트리의 바뀐 파일(커밋 전 변경 포함)
    .\.venv312\Scripts\python.exe harness\select_tests.py --base upgraded # 그 태그 · 커밋 뒤에 바뀐 파일
    .\.venv312\Scripts\python.exe harness\select_tests.py --run           # 고른 테스트를 바로 돌린다
    .\.venv312\Scripts\python.exe harness\select_tests.py --check         # 매핑에 빠진 코드 파일이 있는지만 본다
    .\.venv312\Scripts\python.exe harness\select_tests.py --on-original   # 원본(.venv)에서 새 테스트를 돌리는 순서를 보여 준다

규칙(CLAUDE.md 「영향 범위 선별」): 공용 코드가 바뀌었거나 매핑에 없는 파일이 바뀌었거나 영향 범위를 확정할 수 없으면 전체를 돌린다.
병합 전에는 늘 전체 회귀 테스트를 돌린다. 이 스크립트는 파일을 고치지 않는다(읽기 · 선별 · 실행만).
"""

import fnmatch
import re
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
MAP_FILE = BASE / "docs" / "FEATURE_MAP.md"
CASES = BASE / "tests" / "cases"
APP_DIRS = ("bakerydemo/",)
CODE_SUFFIXES = (".py", ".html", ".json", ".js", ".css")
SKIP_PARTS = ("/migrations/", "/static/", "/media/", "/settings/", "__pycache__", "/fixtures/", "/locale/")
LABEL = "tests.test_features.FeatureTests"


def git(*args):
    out = subprocess.run(["git", *args], cwd=BASE, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return [line for line in out.stdout.splitlines() if line.strip()]


def read_map():
    common, rows, in_common = [], [], False
    for line in MAP_FILE.read_text(encoding="utf-8").splitlines():
        if line.startswith("## 공용 코드"):
            in_common = True
            continue
        if line.startswith("## ") and in_common:
            in_common = False
        if in_common and line.startswith("- `"):
            common.append(line.strip()[3:].rstrip("`"))
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 5 and cells[0].startswith("F-"):
            files = {c.split(":")[0].strip() for c in cells[2].split("·") if c.strip()}
            names = []
            for part in filter(None, (p.strip() for p in cells[3].split(";"))):
                names += [n.strip() for n in part.partition("→")[2].split("·") if n.strip()]
            rows.append({"feature": cells[0], "files": files, "tests": names})
    return common, rows


def changed_files(base):
    files = set(git("diff", "--name-only", base or "HEAD"))
    files |= set(git("ls-files", "--others", "--exclude-standard"))
    return sorted(f.replace("\\", "/") for f in files)


def is_common(path, common):
    return any(fnmatch.fnmatch(path, pattern) for pattern in common)


def select(files, common, rows):
    """(전체를 돌려야 하나, 까닭, 고른 테스트 이름, 기능 ID)."""
    chosen, features, why = [], [], []
    for path in files:
        if is_common(path, common):
            why.append(f"공용 코드: {path}")
            continue
        hit = [r for r in rows if path in r["files"] or any(path == f or path.startswith(f.rstrip("/") + "/") for f in r["files"])]
        if hit:
            for r in hit:
                features.append(r["feature"])
                chosen += [t for t in r["tests"] if t not in chosen]
        elif path.endswith(CODE_SUFFIXES) and path.startswith(APP_DIRS + ("tests/",)) or path in ("requirements.txt",):
            why.append(f"매핑에 없는 파일: {path}")
        # 기록(docs · notes · harness · .claude · CLAUDE.md)은 테스트와 무관하다
    return bool(why), why, chosen, sorted(set(features))


def unmapped_code(common, rows):
    mapped = set().union(*(r["files"] for r in rows)) if rows else set()
    out = []
    for path in git("ls-files", "bakerydemo/"):
        if not path.endswith(CODE_SUFFIXES) or any(part in path for part in SKIP_PARTS):
            continue
        if is_common(path, common) or path in mapped or any(path.startswith(m.rstrip("/") + "/") for m in mapped):
            continue
        out.append(path)
    return out


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):  # 한글 Windows 콘솔(cp949)에서도 「—」 같은 글자가 깨지거나 멈추지 않게
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    base = argv[argv.index("--base") + 1] if "--base" in argv else None
    common, rows = read_map()
    if "--on-original" in argv:
        print("원본(.venv, Python 3.10)에서 새 테스트를 돌리는 순서(작업 트리는 새 판 코드라 직접은 못 돌린다):")
        print("  1. git archive legacy-start | tar -x -C <임시폴더>      # 2022 원본 코드")
        print("  2. 작업 트리의 tests\\ 를 <임시폴더>\\tests\\ 로 복사")
        print("  3. <임시폴더>에서 ..\\.venv\\Scripts\\python.exe manage.py test  # 원본 가상환경으로 모두 통과해야 한다")
        return 0
    if "--check" in argv:
        missing = unmapped_code(common, rows)
        print(f"[매핑 점검] 매핑 행 {len(rows)}개 · 공용 코드 패턴 {len(common)}개 · 매핑에 없는 코드 파일 {len(missing)}개")
        for path in missing:
            print("  빠짐:", path)
        return 1 if missing else 0
    files = changed_files(base)
    run_all, why, chosen, features = select(files, common, rows)
    print(f"[바뀐 파일] {len(files)}개 (기준: {base or '작업 트리 · HEAD'})")
    if not files:
        print("[선별] 바뀐 파일이 없다 — 돌릴 테스트 없음(병합 전에는 전체 회귀)")
        return 0
    if run_all:
        print("[선별] 전체 실행 — " + " · ".join(why[:6]) + (" …" if len(why) > 6 else ""))
        labels = [LABEL]
    elif not chosen:
        print("[선별] 코드와 이어진 테스트가 없다(기록 · 문서만 바뀜) — 병합 전에는 전체 회귀")
        return 0
    else:
        print(f"[선별] 기능 {len(features)}개 · 테스트 {len(chosen)}개: " + " · ".join(features))
        labels = [f"{LABEL}.{name}" for name in chosen]
    for label in labels:
        print("  ", label)
    if "--run" in argv:
        python = BASE / ".venv312" / "Scripts" / "python.exe"
        return subprocess.run([str(python), "manage.py", "test", *labels], cwd=BASE).returncode
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
