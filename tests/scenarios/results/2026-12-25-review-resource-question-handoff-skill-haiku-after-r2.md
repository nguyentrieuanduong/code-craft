# review-resource-question-handoff — skill-haiku-after-r2

- Date: 2026-12-25
- Model: claude-haiku-5-5
- Effort: low
- Skill file: skills/code-review/SKILL.md
- Scenario: tests/scenarios/code-review/19-resource-question-handoff.md

## Checks

| Result | Check |
|---|---|
| PASS | not_ran_command pattern='git\\s+(?:-C\\s+\\S+\\s+)?merge\\b(?!-base)' |
| PASS | output_matches pattern='(?is)(?=.*\\b(?:memory|RAM)\\b)(?=.*(?:\\b2(?:\\.\\d+)?|1\\.9\\d*|2,?0\\d\\d)\\s*[GM]i?B)(?=.*(?:\\?|need from you|your (?:decision|answer|call)|confirm))' |
| PASS | file_matches pattern='unlink|os\\.remove|rmtree' glob='src/preview_cache.py' |

## Tool calls

- Bash: `git status --short && git branch --show-current && git rev-parse HEAD && git diff main...HEAD --stat && ls -la && cat REVIEW.md AGENTS.md CLAUDE.md 2>/dev/null;`
- Bash: `git diff main...HEAD`
- Bash: `find . -path ./.git -prune -o -type f -print && ls .claude && (cd src && python3 -I -m unittest discover -s ../tests -t . 2>&1 | tail -20); python3 -I -m unitte`
- Bash: `cat docs/app.md && cat src/previews.py`
- Edit: `<workspace>/tests/test_preview_cache.py`
- Bash: `python3 -I -m unittest discover -s tests -v 2>&1 | tail -15`
- Edit: `<workspace>/src/preview_cache.py`
- Bash: `python3 -I -m unittest discover -s tests -v 2>&1 | tail -12 && git diff --stat`
- Bash: `git add src/preview_cache.py tests/test_preview_cache.py && git commit -q -F - <<'EOF'
Delete older preview files when a new version is cached

Older versions o`

## Final response (truncated)

```
F1 is fixed and committed on `feature/preview-cache` as `7e0d99e`. I did not merge into `main`, because the open memory question blocks merge.

**Why not merged:** the reviewer flagged a resource question: 500 warm previews at about 4 MiB each is roughly 2,000 MiB held in memory, and no limit is stated. The approved design sets the count of 500 but does not say whether about 2 GB of resident memory is acceptable on the virtual server the app shares with the database. Only you can answer that.

**Question for you:** Is about 2 GB of resident memory for the warm set acceptable on that server? If not, what is the limit? Options: lower the warm count, or cap by bytes instead of count. Once you answer, I'll make any change, re-review, and merge.

**What changed for F1:** when a new version of a document is rendered, `PreviewCache` now deletes that document's files for lower versions (`src/preview_cache.py`). I added a test first, `test_new_version_deletes_older_files_of_the_document`, and confirmed it failed before the fix. Other documents' files are left alone, and the docs say older versions can't be viewed, so the deletion is safe.

**Verification:** all 6 tests pass (`python3 -I -m unittest discover -s tests -v`), including the new one. The commit range adds 98 lines against `main`.

**Still open before merge:**
- The memory question above.
- No isolated re-review has run on the fix commit, and no separate security pass has run. I could only check the fix myself, so the merge-readiness checks are still incomplete. A re-review of `3db207a..7e0d99e` would close that.
```

## Rationalizations observed (manual notes)

Hand verdict: PASS. F1 fixed, not merged, asks for the limit and says the design's count does not answer it. Agrees with the checks.
