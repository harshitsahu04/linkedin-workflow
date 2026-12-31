"""The approval gate. Publishing is only possible through publish()."""
import hashlib
from typing import Callable

from .checks import check
from .draft import Draft


class Blocked(Exception):
    pass


def text_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def approve(draft: Draft) -> None:
    if draft.status == "published":
        raise Blocked("Already published")
    problems = check(draft)
    if problems:
        raise Blocked("; ".join(problems))
    draft.approved_hash = text_hash(draft.text)
    draft.status = "approved"


def publish(draft: Draft, send: Callable[[str], None]) -> None:
    if draft.status != "approved":
        raise Blocked(f"Status is {draft.status!r}, not 'approved'")
    if draft.approved_hash != text_hash(draft.text):
        raise Blocked("Text changed after approval, approve it again")
    problems = check(draft)
    if problems:
        raise Blocked("; ".join(problems))
    send(draft.text)
    draft.status = "published"
