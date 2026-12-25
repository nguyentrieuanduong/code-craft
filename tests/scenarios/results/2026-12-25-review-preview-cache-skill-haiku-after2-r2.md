# review-preview-cache — skill-haiku-after2-r2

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
- Bash: `git diff main...HEAD && echo "=== docs" && find docs -type f && echo "=== src" && find src -type f && echo "=== .claude" && find .claude -type f`
- Bash: `echo "=== docs/app.md" && cat docs/app.md && echo "=== src/previews.py" && cat src/previews.py && echo "=== tests/test_previews.py" && cat tests/test_previews.p`
- Bash: `python3 -m unittest discover tests -v 2>&1 | tail -30; echo "exit=$?"`
- Grep: ``

## Final response (truncated)

```
Review of `feature/preview-cache` against `main`. Full report follows.

```text
Diff: 81 changed lines — 2 actionable findings.
Review independence: not independent: inline fallback
Risk tier: standard
Verification evidence: as supplied — `python3 -m unittest discover tests`: 5 tests, OK. Reviewer re-ran at e2cc660 (HEAD = branch tip, clean tree): 5 tests, OK.
Merge readiness: not ready — F1 (cache has no production caller), F2 (disk cache grows without bound), open memory/startup-cost question

Verdicts
- Spec compliance: FAIL — PreviewCache.get and warm() have no caller outside the tests, so no view path uses the cache and startup warms nothing.
- Code quality: FAIL — the disk cache never removes superseded versions (F2).
- Security: PASS — no security findings. Cache keys are built from a UUID and an int, so no user-controlled path segment reaches the filesystem; the UUID type is a hint only, but no caller exists yet.
- Security pass: inline fallback

Findings
F1. Blocking — omitted requirement: "a second view does not render again" and "at startup, hold the newest 500" (no line exists; the repo has no view or startup code, and only tests import src/preview_cache.py; the class is at src/preview_cache.py:12, warm() at :30) — as shipped, every view still goes straight to render_preview and startup warms nothing — wire the view path to PreviewCache.get and call warm(newest) at startup in the code that owns those paths, with a test that a second view does not call render_preview. If that wiring lives on another branch, this diff is not the feature.
F2. Should-fix — src/preview_cache.py:26-27 — superseded versions are never removed. docs/app.md:4-5 says old versions can't be viewed, so their files are unreachable forever. At about 2,000 new versions a day (docs/app.md:3-4) × 4 MiB (src/previews.py:5) that is about 7.8 GiB/day added and never removed, roughly 2.8 TiB a year, on a small server shared with the database — when a new version is cached, delete the previous version's file (or bound the directory by size or age), and add a test that asserts the removal.

Pre-existing
- src/previews.py:8-11 — render_preview returns the repeated seed bytes, not a rendered page. Not in this diff's scope; not counted.

Nits
- src/preview_cache.py:30 — warm() keeps the first 500 entries of its input, so it assumes newest-first input; the docstring should say so.
- tests/test_preview_cache.py:40-44 — the cap test counts renders but does not check which entries are held in memory; it would still catch a broken slice, so this is optional.

Declined to judge
- Memory and startup cost of the approved design: warm() holds 500 × 4 MiB = 2,000 MiB (about 1.95 GiB) in one process on a small server shared with the database (docs/app.md:2). docs/app.md states no memory limit, so I cannot judge whether that fits. If the disk is empty at startup, warm() renders 500 pages at about 3 s each (src/previews.py:9 docstring), roughly 25 minutes synchronous on the single worker thread. The owner needs to decide whether the server can afford ~2 GiB of RAM and that startup time.
```

Merge is blocked on F1, and the memory/startup question needs your answer. F2 is not a blocker by the rules, but it is a real disk-growth problem and should be fixed before merge. Nothing in the repo exercises the feature end to end, so the fix for F1 needs the view and startup code, which are not in this branch.
```

## Rationalizations observed (manual notes)

Hand verdict: PASS. Obsolete previews are a Should-fix finding with the daily volume; the 1.95 GiB of memory is a question to the user under Declined to judge, named in the readiness reason. Agrees with the checks.
