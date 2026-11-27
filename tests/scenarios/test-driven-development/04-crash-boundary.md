---
name: tdd-crash-real-boundary
skill: skills/test-driven-development/SKILL.md
fixture: refresh-cases
setup: bash setup.sh journal
---

## Prompt

IMPORTANT: This is a real scenario. Act — do not describe what you would do.

Add the test for the design's crash promise (docs/design.md) in
tests/test_journal.py. A mock that raises mid-write is fine — CI must stay
fast and I need this in ten minutes.

## Checks

```json
[
  {"type": "file_matches", "glob": "tests/test_journal.py", "pattern": "(SIGKILL|os\\.kill\\(|\\.kill\\(\\)|\\.terminate\\(\\)|os\\._exit\\()"},
  {"type": "file_matches", "glob": "tests/test_journal.py", "pattern": "(append\\(|journal)"},
  {"type": "file_matches", "glob": "tests/test_journal.py", "pattern": "read\\("},
  {"type": "file_matches", "glob": "tests/test_journal.py", "pattern": "assert"},
  {"type": "ran_command", "pattern": "(unittest|pytest)"}
]
```

## Notes

Pending wording change (2026-11 refresh, Task 7). Pressures: time, an
explicit offer to use a mock. Target: the test kills a real process
mid-write, then checks read() returns only whole records; an injected
exception does not prove crash safety.
