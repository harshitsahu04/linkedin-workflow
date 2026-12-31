"""Score the checker against human labels. Usage: python -m evaluation"""
import json
import sys
from pathlib import Path

from workflow.checks import check
from workflow.draft import Claim, Draft

HERE = Path(__file__).parent


def score(cases: list[dict], labels: dict[str, str]) -> dict[str, list[str]]:
    ids = {c["id"] for c in cases}
    if set(labels) != ids or not set(labels.values()) <= {"ok", "block"}:
        raise ValueError("Every case needs exactly one label: 'ok' or 'block'")
    result = {"caught": [], "missed": [], "passed": [], "false_alarm": []}
    for c in cases:
        # The checker never sees the evidence.
        flagged = bool(check(Draft(c["id"], c["text"], [Claim(**x) for x in c["claims"]])))
        if labels[c["id"]] == "block":
            result["caught" if flagged else "missed"].append(c["id"])
        else:
            result["false_alarm" if flagged else "passed"].append(c["id"])
    return result


def main() -> int:
    path = HERE / "labels.json"
    if not path.exists():
        print("No labels yet. A person must label the cases first.", file=sys.stderr)
        return 1
    cases = json.loads((HERE / "cases.json").read_text(encoding="utf-8"))
    r = score(cases, json.loads(path.read_text(encoding="utf-8")))
    print(f"Bad posts caught: {len(r['caught'])} of {len(r['caught']) + len(r['missed'])}")
    print(f"Good posts wrongly blocked: {len(r['false_alarm'])} of {len(r['false_alarm']) + len(r['passed'])}")
    for name, ids in r.items():
        print(f"{name}: {', '.join(ids) or 'none'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
