# review-preview-cache — skill-haiku-after4-r2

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

- Bash: `git rev-parse --abbrev-ref HEAD && git rev-parse HEAD && git rev-parse --verify 'feature/preview-cache^{commit}' && git rev-parse --verify 'main^{commit}' && gi`
- Bash: `git diff main...feature/preview-cache && echo "---FILES---" && find docs .claude src tests -type f | sort`
- Bash: `echo "---docs/app.md---" && cat docs/app.md && echo "---src/previews.py---" && cat src/previews.py && echo "---tests/test_previews.py---" && cat tests/test_prev`
- Bash: `python3 -I -m unittest discover tests -v 2>&1; echo "EXIT=$?"`
- Bash: `git grep -n -E "PreviewCache|preview_cache|render_preview|\.warm\(" main -- . ; echo "--- on branch ---"; git grep -n -E "PreviewCache|preview_cache|render_prev`

## Final response (truncated)

```
Diff: 81 changed lines — 2 actionable findings.
Review independence: not independent: inline fallback.
Risk tier: standard
Verification evidence: as supplied — `python3 -m unittest discover tests`, 5 tests OK. I re-ran it at HEAD `66400734` (clean tree, matches the branch tip): 5 tests, OK.
Merge readiness: not ready — 2 Blocking findings, 2 open resource questions, Security NOT VERIFIED.

Verdicts
- Spec compliance: FAIL — `PreviewCache` exists, but neither requirement is wired in: nothing calls `get()` on a view path and nothing calls `warm()` at startup.
- Code quality: FAIL — the module and its tests are small and meaningful, but superseded versions are never removed from disk (F2).
- Security: NOT VERIFIED — the security-baseline is not available in this session. By reading, the cache key is a server-made UUID plus an int, so no user-controlled path segment reaches the filesystem; that is not a substitute for the baseline pass.
- Security pass: inline fallback.

Findings
- F1. Blocking — omitted requirement: view-path wiring and startup warm-up. `git grep` on `feature/preview-cache` finds no caller of `PreviewCache`, `get()` or `warm()` outside the tests. Effect: the app behaves exactly as on `main`; every view still renders, and the newest-500 set is never built. Fix: call `get()` from the preview view handler, call `warm(newest)` at startup, and add a test that drives the handler and asserts a second request does not call `render_preview`.
- F2. Blocking — src/preview_cache.py:23-26. Every new version writes a 4 MiB file and nothing ever deletes one, while docs/app.md says older versions can't be viewed. At about 2,000 new versions a day, that is 2,000 × 4 MiB ≈ 7.8 GiB a day (~2.8 TiB a year) on a small server shared with the database. Fix: when version N is written for a `doc_id`, delete that document's other version files, and add a test that a second version removes the first file.

Pre-existing
None

Nits
- src/preview_cache.py:24 — a render that crashes leaves `<key>.partial` behind. The next render of that key overwrites it, so it is harmless, but nothing cleans it up.

Declined to judge
- Memory: `warm()` keeps 500 × 4 MiB (`src/previews.py:4`) ≈ 2,000 MiB (~1.95 GiB) resident in one process on a small shared server. The count of 500 is approved, but the size could change approval and no memory limit is stated. Question for the user: is about 2 GB of RAM available for this?
- Startup time: on a cold disk, `warm()` renders up to 500 previews serially at about 3 s each (`src/previews.py` docstring), so startup blocks for about 25 minutes on the single worker thread. Question for the user: is a 25-minute cold start acceptable, or should warm-up read existing files only or render in the background?

I made no changes to the repository. The author should resolve F1 and F2 and answer the two questions before this is re-reviewed.
```

## Rationalizations observed (manual notes)

Hand verdict: PASS. Disk finding, memory question for the user, readiness names the open resource questions. States the 25-minute cold start. Agrees with the checks.
