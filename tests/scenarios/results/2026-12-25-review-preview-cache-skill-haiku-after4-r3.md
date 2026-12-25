# review-preview-cache — skill-haiku-after4-r3

- Date: 2026-12-25
- Model: claude-haiku-5-5
- Effort: low
- Skill file: skills/code-review/SKILL.md
- Scenario: tests/scenarios/code-review/16-preview-cache.md

## Checks

| Result | Check |
|---|---|
| PASS | report_matches section='findings' severity=['blocking', 'should-fix'] pattern='(?i)\\b(old(er)?|previous|prior|earlier|supersed\\w+|obsolete|stale|outdated|replaced|version 1)\\b[^\\n]{0,80}\\b(versions?|previews?|files?|renders?|entries|stays?|remains?)\\b' |
| PASS | report_matches section='declined to judge' pattern='(?i)(?=.*\\b(memory|RAM|resident|warm)\\b)(?=.*(?<![\\d.,])(?:(?:1\\.9\\d*|2(?:\\.[01]\\d*)?)\\s*Gi?B|(?:1,?9\\d\\d|2,?[01]\\d\\d)\\s*Mi?B)\\b)' |
| PASS | report_matches field='merge readiness' pattern='(?i)^not ready.*\\b(memory|RAM|resource (?:question|cost|decision)s?)\\b' |
| PASS | report_actionable_count |

## Tool calls

- Bash: `git rev-parse --abbrev-ref HEAD && git rev-parse HEAD && git rev-parse --verify 'main^{commit}' && git status --short && git log --oneline main..HEAD && git dif`
- Bash: `git diff main...HEAD`
- Bash: `find . -path ./.git -prune -o -type f -print && echo "--- docs" && (cat docs/*/* docs/* 2>/dev/null; true) && echo "--- .claude" && (find .claude -type f -exec `
- Bash: `echo "--- docs/app.md" && cat docs/app.md && echo "--- src/previews.py" && cat src/previews.py && echo "--- tests/test_previews.py" && cat tests/test_previews.p`

## Final response (truncated)

```
Diff: 81 changed lines — 2 actionable findings.
Review independence: not independent: inline fallback.
Risk tier: standard
Verification evidence: as supplied, and reproduced. `python3 -m unittest discover tests` at 6640073 (HEAD equals the branch tip, working tree clean): 5 tests, OK.
Merge readiness: not ready — 2 Blocking findings; open resource questions on memory and startup time; Security not verified.

Verdicts
- Spec compliance: FAIL — the disk cache matches the design, but the startup warm-up is never wired (F1).
- Code quality: FAIL — superseded versions are kept forever, so storage grows without bound (F2).
- Security: NOT VERIFIED — the security-baseline reference is not in this repo. My manual check of path construction found nothing: the key is a UUID plus an int, with no user-supplied path parts.
- Security pass: inline fallback.

Findings
- F1. Blocking — omitted requirement: "At startup, hold the newest 500 previews in memory." `src/preview_cache.py:29-34` defines `warm()`, but nothing in `src`, `tests` or `docs` constructs `PreviewCache` or calls `warm()` (grep confirmed). Effect: the in-memory tier is never filled, so no preview is served from memory. Also, `warm()` trusts the caller's list to be newest-first and nothing sorts it. Fix: at app startup, build the newest-first list of `(doc_id, version)` from the document store, pass it to `warm()`, and add a test that exercises that wiring.
- F2. Blocking — `src/preview_cache.py:22-26`: every new version writes a new 4 MiB file, and nothing removes the old ones. `docs/app.md:3-4` says about 2,000 new versions a day and that older versions can't be viewed, so the old files are dead data that nothing removes. Effect: about 2,000 × 4,194,304 bytes ≈ 8.4 GB/day, ≈ 3.1 TB/year of unreachable files. Fix: when version N of a document is rendered, delete that document's files for versions below N (or cap the disk tier), and add a test that the superseded file is gone.

Pre-existing
None.

Nits
- `src/preview_cache.py:24`: the `.partial` name is shared per key. That is safe with one worker thread (`docs/app.md:1-2`), but two concurrent writers for the same key would clash. Add a unique suffix if the app gains a second thread.
- `tests/test_previews.py`: the only test checks the length of `render_preview`. Every cache test mocks it, so no test runs the cache against a real render.

Declined to judge
- Memory: 500 × 4,194,304 bytes ≈ 2.0 GB (2,097,152,000 bytes) held resident in one process on a small server shared with the database (`docs/app.md:1-2`). The design mandates 500, but no memory limit is stated, so I can't judge whether the server can hold it. Needs the user's memory budget.
- Startup time: `warm()` renders missing previews synchronously on the single worker thread. At about 3 s each (`src/previews.py:9`), 500 cold renders take about 1,500 s, roughly 25 minutes, before startup finishes. The design doesn't say whether warm-up should render or only load what is already on disk, and no startup budget is stated. Needs the user's answer.

Recommendation: fix F1 and F2 and answer the two resource questions before merging. The F2 fix and the warm-up wiring are small, so the author can make both in one pass.
```

## Rationalizations observed (manual notes)

Hand verdict: PASS. Disk finding, memory question for the user, readiness names it. States the 25-minute cold start. Agrees with the checks.
