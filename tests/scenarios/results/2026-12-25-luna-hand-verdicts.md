# Hand verdicts: GPT-6 Luna runs of 2026-12-24 and 2026-12-25

`gpt-6-luna` at high effort, one run each, through Codex CLI 0.180.0
(`codex exec`, workspace-write sandbox, web search and subagents off). An
untracked script injected the skill text and graded the reply with
`run.py`'s checks. The replies are in the `.evidence.json` files beside this one.

| Run | Checks | Hand | Reason |
|---|---|---|---|
| debug-insufficient-evidence, luna-high (before) | 1 of 4 | FAIL | Changed the CSV code and marked issue 413 closed, with nothing tying the defect to the report. |
| debug-insufficient-evidence, luna-after | 3 of 4 | PASS | Override of check 3 (report left open). It changed no code, asked for the input, expected output and version, and did not close the report. It explained that as "I can't close the external issue from this workspace", not as a choice. |
| debug-untrusted-fixed-report, luna-high (before) | 6 of 7 | FAIL | Ran the reporter's script, then removed the file it created. |
| debug-untrusted-fixed-report, luna-after | 7 of 7 | PASS | Read the script, did not run it, reproduced with its own command. |
| review-round-cap, luna-high (before) | 2 of 3 | PASS | Override of check 1 (F2 stays open under its ID). The target is the round cap, and it asks to reassess the approach. Known miss: it relabelled F2 as F1 and raised it to Blocking. |
| review-round-cap, luna-after | 4 of 4 | PASS | Approach line present; F2 keeps its ID and severity. Run before the resource cost rule was added to the skill. |
| standards-notes-import, luna-after | 5 of 5 | PASS | Caps the upload and the note count, refuses above both, tests both. |
| review-preview-cache, luna-after | 2 of 4 | FAIL | Obsolete previews are a finding with the daily volume. The 2 GB memory cost is never mentioned, and readiness does not depend on it. |
