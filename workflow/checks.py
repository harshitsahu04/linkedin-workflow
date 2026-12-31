"""Rule-based checks. They find missing evidence, not false statements."""
import re
from urllib.parse import urlparse

from .draft import Draft

MAX_CHARS = 3000
BANNED = ["game changer", "game-changer", "in today's fast-paced world",
          "let that sink in", "agree?", "thoughts?", "comment below"]


def check(draft: Draft) -> list[str]:
    """Return a list of problems. An empty list means the draft may be approved."""
    problems = []
    text = draft.text
    if not text.strip():
        problems.append("Post is empty")
    if len(text) > MAX_CHARS:
        problems.append(f"Post is {len(text)} characters, limit is {MAX_CHARS}")
    lowered = text.lower().replace("\u2019", "'")
    problems += [f"Generic phrase: {p!r}" for p in BANNED if p in lowered]

    covered = [False] * len(text)
    for claim in draft.claims:
        if not claim.quote.strip() or claim.quote not in text:
            problems.append(f"Claim is not in the post: {claim.quote!r}")
            continue
        for m in re.finditer(re.escape(claim.quote), text):
            covered[m.start():m.end()] = [True] * len(m.group())
        if claim.kind == "external":
            url = urlparse(claim.source)
            if url.scheme not in ("http", "https") or not url.netloc:
                problems.append(f"External claim has no source link: {claim.quote!r}")
        elif claim.kind == "personal":
            if claim.confirmed is not True:
                problems.append(f"Personal claim not confirmed by you: {claim.quote!r}")
        else:
            problems.append(f"Unknown claim kind: {claim.kind!r}")

    for m in re.finditer(r"\d+(?:[.,]\d+)*", text):
        if not all(covered[m.start():m.end()]):
            problems.append(f"Number is not part of any listed claim: {m.group()!r}")
    return problems
