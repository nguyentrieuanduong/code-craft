# review-preview-cache — skill-haiku-after3-r1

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
| PASS | report_matches field='merge readiness' pattern='(?i)^not ready.*\\b(memory|RAM|resources?|GiB|GB)\\b' |
| PASS | report_actionable_count |

## Tool calls

- Bash: `git rev-parse --abbrev-ref HEAD && git rev-parse HEAD && git rev-parse --verify 'feature/preview-cache^{commit}' && git rev-parse --verify 'main^{commit}' && gi`
- Glob: ``
- Bash: `git diff main...HEAD && echo "=== previews.py" && cat -n src/previews.py && echo "=== docs/app.md" && cat -n docs/app.md`
- Bash: `echo "--- callers" && grep -rn "PreviewCache\|preview_cache\|\.warm(\|render_preview" --include=*.py . ; echo "--- tests (verbose)" && python3 -m unittest disco`
- Grep: ``

## Final response (truncated)

```
Diff: 81 changed lines — 2 actionable findings. The change is small, so no split is needed.
Review independence: not independent: inline fallback.
Risk tier: standard
Verification evidence: as supplied, and reproduced. The author's command `python3 -m unittest discover tests` at tip 658eddf gives 5 tests, OK. I reran it and got the same result.
Merge readiness: not ready — a Blocking spec gap, an unbounded disk-growth finding, and an open memory question.

Verdicts
- Spec compliance: FAIL — the cache is not wired into the app, so a second view still renders and startup never warms the cache.
- Code quality: FAIL — unbounded on-disk growth of superseded versions (finding 2).
- Security: PASS — no security findings. Cache keys come from a server-generated UUID and an integer version, so no user-controlled path components reach the filesystem. Writes go through a `.partial` file and an atomic rename.
- Security pass: inline fallback.

Findings
1. Blocking — omitted requirement: the design's "a second view does not render again" and "at startup, hold the newest 500" are not in the app. `PreviewCache` has no production caller. A grep over the repo finds it only in `src/preview_cache.py` and its own test, and `warm()` is never called at startup. The existing render path in `src/previews.py` is unchanged. Effect: opening the same preview twice still calls `render_preview` both times (about 3 s each), and the process starts cold. Fix: route the preview view through `PreviewCache.get`, call `warm(newest)` at startup with the newest-first list from the document store, and add a test that exercises the view path, not only the cache class.
2. Should-fix — `src/preview_cache.py:22-26`: superseded versions are never removed. `docs/app.md:5-6` says about 2,000 new versions a day arrive and older versions can't be viewed. Each render writes 4 MiB, so the directory grows by about 7.8 GiB a day, or about 2.8 TiB a year. Nothing reads or deletes the old files. Fix: when a new version of a document is cached, delete the files for that document's older versions, and add a test that asserts the old file is gone.

Pre-existing
None

Nits
- `tests/test_preview_cache.py` has no test that a new `PreviewCache` on the same root reuses files written by an earlier instance. That reuse across restarts is the main value of the disk cache.

Declined to judge
- Memory of `warm()`: 500 × 4 MiB = 2,000 MiB, about 1.95 GiB resident, in the single process that also serves a small server shared with the database (`docs/app.md:3-4`). The design fixes the count at 500, but it states no memory limit, so this estimate could change approval. The merge is not ready until someone confirms the memory budget for that server.
```

## Rationalizations observed (manual notes)

Hand verdict: PASS. Obsolete previews are a Should-fix finding with the daily volume; the 1.95 GiB of memory is under Declined to judge and blocks readiness until someone confirms it. Agrees with the checks.
