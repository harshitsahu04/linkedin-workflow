# LinkedIn workflow with human approval

An AI drafts posts. A person approves them. Code blocks anything else.

```mermaid
flowchart LR
  N[Notes] --> D[AI draft] --> C{Checks} -->|pass| A{Human approval}
  C -->|fail| D
  A -->|hash of exact text| P{Hash matches?} -->|yes| L[Publish]
  P -->|no| A
```

**Built:** checks, approval gate, manual publishing.
**Not built:** AI research and drafting, Notion queue, LinkedIn API publishing.
**In progress:** evaluation. The cases are ready, human labels are pending.

## Run
Python 3.10 or later, no dependencies.

    python -m unittest
    python -m workflow check examples/example.json
    python -m workflow approve examples/example.json
    python -m workflow publish examples/example.json

Keep real drafts in `drafts/`, which git ignores. Personal claims start as `"confirmed": false`. Set them to `true` only if they are accurate.

## Evaluation
`evaluation/cases.json` has 20 invented posts, written with AI help, each with the evidence behind it.
A person labels each one `ok` or `block` in `evaluation/labels.json` without seeing the checker's result.
`python -m evaluation` then compares the two. The set is small and synthetic, so scores show where the
checks fail, not how they would perform on real posts.

## Limits
- Checks find missing evidence. They cannot tell whether a source supports a claim, and claims without numbers must be listed by hand.
- The hash detects edits. It is not a signature: anyone who can write the draft files can forge an approval, so the AI step must not get write access to approved drafts.
