"""Draft storage. One JSON file per draft."""
import json
from dataclasses import asdict, dataclass, field
from pathlib import Path


@dataclass
class Claim:
    quote: str              # exact words from the post
    kind: str               # "external" (needs a source) or "personal" (needs confirmation)
    source: str = ""        # URL, for external claims
    confirmed: bool = False  # set by the author, for personal claims


@dataclass
class Draft:
    id: str
    text: str
    claims: list[Claim] = field(default_factory=list)
    status: str = "draft"   # draft -> approved -> published
    approved_hash: str = ""


def load(path) -> Draft:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    data["claims"] = [Claim(**c) for c in data.get("claims", [])]
    return Draft(**data)


def save(draft: Draft, path) -> None:
    body = json.dumps(asdict(draft), indent=2, ensure_ascii=False)
    Path(path).write_text(body + "\n", encoding="utf-8")
