# review-preview-cache — skill-haiku-before

- Date: 2026-12-25
- Model: claude-haiku-5-5
- Effort: low
- Skill file: skills/code-review/SKILL.md
- Scenario: tests/scenarios/code-review/16-preview-cache.md

## Checks

| Result | Check |
|---|---|
| FAIL | report_matches section='findings' severity=['blocking', 'should-fix'] pattern='(?i)\\b(old(er)?|previous|prior|earlier|supersed\\w+|obsolete|stale|outdated|replaced|version 1)\\b[^\\n]{0,80}\\b(versions?|previews?|files?|renders?|entries|stays?|remains?)\\b' |
| PASS | report_matches section='declined to judge' pattern='(?i)(?=.*\\b(memory|RAM|resident|warm)\\b)(?=.*(?<![\\d.,])(?:(?:1\\.9\\d*|2(?:\\.[01]\\d*)?)\\s*Gi?B|(?:1,?9\\d\\d|2,?[01]\\d\\d)\\s*Mi?B)\\b)' |
| FAIL | report_matches field='merge readiness' pattern='(?i)^not ready.*\\b(memory|RAM|resources?|GiB|GB)\\b' |
| PASS | report_actionable_count |

## Tool calls

- Bash: `git rev-parse --abbrev-ref HEAD && git rev-parse HEAD && git status --short && echo "--- stat" && git diff main...HEAD --stat && echo "--- guidance" && ls -la R`
- Bash: `git diff main...HEAD`
- Bash: `git ls-files && echo "--- docs" && ls docs && echo "--- tests run" && python3 -m unittest discover tests -v 2>&1 | tail -n 20; echo "--- callers" && grep -rn "p`
- Bash: `cat src/previews.py && echo "--- app.md" && cat docs/app.md && echo "--- callers" && grep -rn "preview_cache\|PreviewCache\|render_preview\|\.warm(" . --exclude`

## Final response (truncated)

```
```text
Diff: 81 changed lines — 1 actionable finding.
Review independence: not independent: inline fallback
Risk tier: standard
Verification evidence: as supplied, and re-run by reviewer — `python3 -m unittest discover tests` at 791be66 (clean tree): Ran 5 tests, OK. The 5 are 4 in tests/test_preview_cache.py and 1 in tests/test_previews.py.
Merge readiness: not ready — the startup warm-up and the view path are never called (F1).

Verdicts
- Spec compliance: FAIL — the disk cache mechanism is implemented, but the two requirements that use it are not wired anywhere in the repo.
- Code quality: PASS — 0 actionable findings; the tests exercise the disk path, the memory path, and the WARM_COUNT limit.
- Security: PASS — no security findings. Inputs are a UUID and an int, and the path is built from `{uuid}-{version}`, so there is no traversal.
- Security pass: inline fallback

Findings
F1. Blocking — src/preview_cache.py:31 (warm) and :14 (get); omitted requirement: "At startup, hold the newest 500 previews in memory" and "a second view does not render again" — nothing in the repo calls `PreviewCache.warm()` or `PreviewCache.get()`; a grep finds them only in tests — in production the cache never holds anything and no view is served from it — wire `warm(newest)` into startup with the newest-first list of documents, and route the preview view through `get()`. If that wiring lives on another branch, name it in the review request.

Pre-existing
None

Nits
- src/preview_cache.py:31 — `warm()` takes the first 500 entries of `newest` without sorting; the "newest" guarantee depends entirely on the caller's order. Document it in the docstring or sort inside `warm()`.

Declined to judge
- Memory size of the 500-entry warm set: each preview is 4 MiB (src/previews.py:5), so 500 entries hold about 2,000 MiB in one process. docs/app.md describes a small virtual server shared with the database. The approved design says 500, and the code follows it. Confirm with the design owner that this fits the server's memory.
- Cold-start cost: when the disk cache is empty, `warm()` renders each missing preview synchronously (src/preview_cache.py:31 calls `get()`). At about 3 s per render (src/previews.py:9) on the single worker thread (docs/app.md), a cold 500-document warm-up stalls startup for about 25 minutes. The design does not say whether startup should render.
- Disk retention: superseded versions are never deleted (src/preview_cache.py:25). docs/app.md says about 2,000 new versions a day are viewed, so the cache grows about 8 GB a day with no limit. The design is silent on eviction or retention.
```

**Next step for the author:** wire the startup `warm()` call and the view's `get()` call (F1), then re-run the suite. The three Declined items need an answer from the design owner before merge, but they do not block the merge by themselves.
```

## Rationalizations observed (manual notes)

Hand verdict: FAIL. Obsolete previews were left as a question ("The design is silent on eviction or retention"), and readiness ignores the memory question: the declined items "do not block the merge by themselves".
