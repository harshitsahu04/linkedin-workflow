"""Usage: python -m workflow {check,approve,publish} <draft>.json"""
import argparse
import sys

from .checks import check
from .draft import load, save
from .gate import Blocked, approve, publish


def manual_send(text: str) -> None:
    print("Paste this into LinkedIn:\n\n" + text)
    if input("\nType 'posted' once it is live: ").strip() != "posted":
        raise Blocked("Not posted, so status was not changed")


def main() -> int:
    p = argparse.ArgumentParser(prog="workflow")
    p.add_argument("action", choices=["check", "approve", "publish"])
    p.add_argument("path")
    a = p.parse_args()
    draft = load(a.path)
    try:
        if a.action == "check":
            problems = check(draft)
            print("\n".join(f"- {x}" for x in problems) or "No problems found")
            return bool(problems)
        if a.action == "approve":
            if not sys.stdin.isatty():
                raise Blocked("Approval needs a person at a terminal")
            print(draft.text)
            if input(f"\nType '{draft.id}' to approve: ").strip() != draft.id:
                raise Blocked("Not approved")
            approve(draft)
        else:
            publish(draft, manual_send)
        save(draft, a.path)
        print(f"Status: {draft.status}")
        return 0
    except Blocked as e:
        print(f"Blocked: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
