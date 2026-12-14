"""기대값을 원본에서 한 번 꺼내 tests/expected/에 쓴다(2022 원본 가상환경 .venv로만 돈다).

    .\.venv\Scripts\python.exe tests\capture_expected.py

테스트 DB(메모리)에 예제 데이터를 넣고, 원본이 내는 화면과 API의 출력을 tests/helpers.py의 collect()로 뽑아 파일 하나에 값 하나씩 쓴다.
기능 중심 테스트를 만들 때만 쓴다. 기준점 커밋 뒤에는 돌리지 않고, 기대값 파일은 고치지 않는다(CLAUDE.md 「폴더」).
"""

import json
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "bakerydemo.settings.dev")

import django  # noqa: E402

django.setup()

from django.test import Client  # noqa: E402
from django.test.runner import DiscoverRunner  # noqa: E402

from tests.helpers import EXPECTED_DIR, collect, jsonable, load_example_data  # noqa: E402


def main():
    if os.listdir(EXPECTED_DIR) if os.path.isdir(EXPECTED_DIR) else []:
        sys.exit(f"{EXPECTED_DIR}에 이미 기대값이 있다. 기대값은 고치지 않는다 — 다시 만들려면 사람이 먼저 지운다.")
    import wagtail

    print("원본 판:", wagtail.__version__, "· Django", django.get_version(), "· Python", sys.version.split()[0])
    runner = DiscoverRunner(verbosity=0, interactive=False)
    runner.setup_test_environment()  # 테스트 실행과 같은 조건(DEBUG=False · 메일 메모리)
    old = runner.setup_databases()
    try:
        load_example_data()
        out = jsonable(collect(Client()))
    finally:
        runner.teardown_databases(old)
        runner.teardown_test_environment()
    os.makedirs(EXPECTED_DIR, exist_ok=True)
    for name, value in out.items():
        with open(os.path.join(EXPECTED_DIR, f"{name}.json"), "w", encoding="utf-8") as f:
            json.dump(value, f, ensure_ascii=False, indent=2, sort_keys=True)
            f.write("\n")
    print(f"기대값 {len(out)}개를 {EXPECTED_DIR}에 썼다.")


if __name__ == "__main__":
    main()
