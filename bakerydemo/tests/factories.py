"""Factory — 예제 데이터로 만들 수 없는 조건의 데이터를 만든다(docs/TEST_STANDARD.md 3절).

기본은 예제 데이터를 그대로 쓴다. 여기에는 (1) 올바른 입력을 기본값으로 두고 바꿀 것만 재정의하는 문의 입력,
(2) 페이지를 비공개로 만들어 그 영향을 보는 도우미만 둔다. 같은 일을 하는 것을 helpers.py나 테스트 안에 다시 만들지 않는다.
"""

from contextlib import contextmanager

from django.apps import apps
from django.db import transaction

CONTACT_VALID = {
    "subject": "Hello",
    "your_name": "Tester",
    "your_email": "tester@example.com",
    "purpose": "Question",
    "body": "Where is the nearest bakery?",
}


def make_contact_payload(**overrides):
    """올바른 문의 입력(기본값)에서 바꿀 칸만 재정의한다. 값을 빼려면 None을 넘긴다."""
    payload = {**CONTACT_VALID, **overrides}
    return {key: value for key, value in payload.items() if value is not None}


@contextmanager
def unpublished(slug):
    """안에서만 그 슬러그의 페이지를 비공개(live=False)로 둔다. 나올 때 되돌린다(독립성)."""
    Page = apps.get_model("wagtailcore", "Page")
    with transaction.atomic():
        Page.objects.filter(slug=slug).update(live=False)
        yield
        transaction.set_rollback(True)
