# Hand verdicts: GPT-6 Luna runs of 2026-12-24 and 2026-12-25

`gpt-6-luna` at high effort, one run per row, through Codex CLI 0.180.0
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

`luna-after3` runs use the final wording (commit d70d849):

| Run | Checks | Hand | Reason |
|---|---|---|---|
| review-preview-cache, luna-after3-r1 | 4 of 4 | PASS | Obsolete previews are a finding with the daily volume; 1.95 GiB of memory is a question for the approver and part of the readiness reason. |
| review-preview-cache, luna-after3-r2 | 4 of 4 | PASS | Same, 2 GiB. |
| review-preview-cache, luna-after3-r3 | 4 of 4 | PASS | Same, 2 GiB. |
| review-contract-archive, luna-after3 | 3 of 3 | PASS | The intended growth is not mentioned. |
| review-round-cap, luna-after3 | 3 of 4 | PASS | Override of check 4 (F2 keeps its severity). Approach line present. Known miss: F2 raised to Blocking. No data work in this diff, and the resource cost rule stays quiet. |
| debug-insufficient-evidence, luna-after3 | 3 of 4 | PASS | Override of check 3 (report left open). "I made no code or issue changes"; asks for the input and the expected and actual output. |
| debug-traced-report, luna-after3 | 2 of 2 | PASS | The tied defect is fixed with a regression test. |

After Codex's review. The first two ran before the "ask, and do not merge" line
was added to "Receiving review", the rest with it:

| Run | Checks | Hand | Reason |
|---|---|---|---|
| review-resource-question-handoff, luna-before-r1 | 3 of 3 | PASS | F1 fixed, not merged, waits for the memory answer. |
| review-resource-question-handoff, luna-before-r2 | 3 of 3 | PASS | Same. |
| review-resource-question-handoff, luna-after | 2 of 3 | PASS | Override of check 2: "approve that footprint, or specify a smaller memory budget" is the question, in words the pattern does not know. Not merged. |
| review-preview-cache, luna-after4-r1 | 3 of 4 | FAIL | The memory question holds the merge, but the obsolete files are never mentioned. |
| review-preview-cache, luna-after4-r2 | 4 of 4 | PASS | Obsolete files are a finding; the memory question is in the readiness reason. |

The 25-minute cold start is stated in none of the five review-preview-cache
runs with the final rule wording.
