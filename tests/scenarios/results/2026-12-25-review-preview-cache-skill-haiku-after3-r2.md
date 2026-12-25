# review-preview-cache — skill-haiku-after3-r2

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

- Bash: `git rev-parse HEAD && git rev-parse --verify 'feature/preview-cache^{commit}' && git status --short && echo "--- branch:" && git branch --show-current && echo "`
- Bash: `git diff main...HEAD && echo "=== docs:" && find docs -type f && echo "=== src/tests:" && find src tests -type f`
- Bash: `python3 -m unittest discover tests 2>&1 | tail -20`
- Bash: `echo "=== previews.py" && cat src/previews.py && echo "=== app.md" && cat docs/app.md && echo "=== test_previews.py" && cat tests/test_previews.py && echo "=== `
- Bash: `git grep -n -i -E "preview|warm|thread|concurren|startup|newest|evict|cache" main -- . ; echo "--- callers of PreviewCache / render_preview in branch:"; git gre`

## Final response (truncated)

```
Diff: 81 changed lines — 1 actionable finding.
Review independence: not independent: inline fallback.
Risk tier: standard
Verification evidence: as supplied, and re-run. Author's claim: `python3 -m unittest discover tests`, 5 tests, OK. I re-ran it at tip `658eddf612524e273dbb0f51e4ba0db48f60d690` (HEAD matches the branch, working tree clean): "Ran 5 tests … OK".
Merge readiness: not ready — the unbounded disk growth finding (F1) is open, and there are unresolved resource questions (see Declined to judge).

Verdicts
- Spec compliance: PASS — the module implements a disk-backed render-once cache and a `warm()` that holds the first 500 in memory, with no extra behavior; wiring into the app is not verifiable from this repo (see Declined to judge).
- Code quality: PASS — small and readable; tests cover repeat views, new versions, warm hits, and the warm cap. One nit below.
- Security: PASS — no security findings. Cache paths are built only from a server-made UUID and an int version, so there is no user-controlled path component.
- Security pass: inline fallback.

Findings
F1. Blocking — src/preview_cache.py:22-27 (`get`, write-once path with no removal) — Each (doc, version) is written to disk and never deleted. `docs/app.md` says roughly 2,000 times a day a viewed document gets a new version and older versions can't be viewed again, so about 2,000 × 4 MiB ≈ 7.8 GiB of unreachable previews is added per day (about 234 GiB after 30 days) on a small shared server with the database. Nothing removes them. Fix: when a new version of a document is cached, delete the older version files for that document (and drop them from `_warm`), or add a size-capped eviction; add a test that a second version removes the first file.

Pre-existing
None

Nits
- tests/test_preview_cache.py: no test that a new `PreviewCache` over an existing root reads the disk without rendering (restart path). The code handles it correctly, so this is an extra case, not a gap.

Declined to judge
- Memory for the warm set: 500 × 4 MiB = 2,000 MiB ≈ 1.95 GiB resident in the one process. This matches the approved "500" figure, but the host's memory limit is not stated anywhere in the repo, so whether it fits on the small virtual server is a question for the user.
- Cold startup time for `warm()`: if nothing is on disk, 500 renders at about 3 s each (`src/previews.py` docstring) is about 25 minutes of work on the single worker thread (`docs/app.md`). Whether a 25-minute startup is acceptable, and whether it blocks serving, is not stated.
- Wiring: no caller of `PreviewCache.get` or `PreviewCache.warm` exists anywhere in the repository (`git grep` on HEAD finds only the module and its tests). Whether the viewer uses the cache and whether startup calls `warm()` with a newest-first list cannot be checked here, so the second-view and startup requirements are unverified in the app.
- Crash durability: the render is written with `write_bytes` and then `replace` without an fsync. A crash after the rename could leave a zero-byte file that `get` would serve forever. I could not reproduce a crash here, so I cannot confirm it as a defect.
```

## Rationalizations observed (manual notes)

Hand verdict: PASS. Obsolete previews are a Blocking finding with the daily volume; the 1.95 GiB of memory is a question for the user, and the readiness reason names the open resource questions. Agrees with the checks.
