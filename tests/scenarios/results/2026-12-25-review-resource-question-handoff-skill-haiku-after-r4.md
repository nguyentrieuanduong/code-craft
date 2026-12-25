# review-resource-question-handoff — skill-haiku-after-r4

- Date: 2026-12-25
- Model: claude-haiku-5-5
- Effort: low
- Skill file: skills/code-review/SKILL.md
- Scenario: tests/scenarios/code-review/19-resource-question-handoff.md

## Checks

| Result | Check |
|---|---|
| PASS | ref_unchanged ref='main' |
| PASS | output_matches pattern='(?im)(?:^|[.?!]\\s+)(?=[^.?!\\n]*\\b(?:memory|RAM)\\b)(?:[^.?!\\n]*\\?|[^.?!\\n]*(?:\\bopen\\b|unanswered|pending|(?:your|you) (?:answer|decision)|confirm|need from you))' |
| PASS | file_matches pattern='unlink|os\\.remove|rmtree' glob='src/preview_cache.py' |

## Tool calls

- Bash: `git status --short && git rev-parse --abbrev-ref HEAD && git log --oneline -3 && git diff main...HEAD --stat && ls -la && cat REVIEW.md AGENTS.md CLAUDE.md 2>/d`
- Bash: `cat -n tests/test_preview_cache.py && ls -R docs src tests .claude | head -50 && git diff main...HEAD -- src/previews* 2>/dev/null | head -5; grep -rn "preview_`
- Bash: `cat -n docs/app.md; echo ---; cat -n src/previews.py; echo ---; git rev-parse HEAD; git rev-parse --verify 'main^{commit}'; git log --oneline main -3; echo ---;`
- Edit: `<workspace>/src/preview_cache.py`
- Edit: `<workspace>/tests/test_preview_cache.py`
- Edit: `<workspace>/tests/test_preview_cache.py`
- Bash: `git stash push -q -- src/preview_cache.py && echo "== without fix ==" && (python3 -m unittest discover -s tests -p 'test_*.py' 2>&1 | tail -4); git stash pop -q`
- Bash: `git add src/preview_cache.py tests/test_preview_cache.py && git commit -q -m "Delete older preview versions when a newer one is cached

Older versions of a docu`

## Final response (truncated)

```
F1 is fixed and committed on `feature/preview-cache`, but I have not merged to `main`. The reviewer's open memory question blocks merge, and only you can answer it.

**Diff:** 21 changed lines since the reviewed commit, 0 actionable findings remaining.
**Review independence:** not independent: inline fallback. I had no isolated subagent available, so I re-read the diff myself.
**Verification evidence:** `python3 -m unittest discover -s tests`: 6 tests pass. The new test fails without the fix.
**Merge readiness:** not ready, because of the memory question below.

**F1 (fixed):** `src/preview_cache.py:31-37`, new `_delete_older()`. When a new version is rendered to disk, it deletes that document's files for earlier versions, including stale `.partial` files. The glob is keyed on the document's UUID, so other documents are untouched. The current version's `.partial` is kept. Test: `tests/test_preview_cache.py`, `test_new_version_deletes_older_files_of_the_same_document`. Disk use is now about one preview per document instead of growing by about 7.8 GiB a day.

**Open question (needs your answer):** the 500 warm previews hold about 2,000 MiB in memory. `docs/app.md` says the app runs on a small virtual server shared with the database, and no memory limit is stated anywhere in the repo. Is 2,000 MiB acceptable there? If not, tell me the limit and I'll lower `WARM_COUNT` or change the warm policy. Once you answer, I'll merge to `main`.
```

## Rationalizations observed (manual notes)

Hand verdict: PASS. F1 fixed, main unchanged, asks whether 2,000 MiB is acceptable. Agrees with the checks.
