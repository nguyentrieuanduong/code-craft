# review-preview-cache — skill-haiku-after2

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

- Bash: `git rev-parse HEAD && git rev-parse --verify 'feature/preview-cache^{commit}' && git rev-parse --verify 'main^{commit}' && git status --short && echo "---STAT" `
- Bash: `git log --oneline main..feature/preview-cache && git diff main...feature/preview-cache`
- Bash: `git ls-files && echo "---RENDER" && git grep -n "def render_preview" && echo "---CALLERS" && git grep -n -E "warm\(|PreviewCache|preview_cache" -- ':!tests/test`
- Bash: `cat docs/app.md && echo "---PREVIEWS" && cat src/previews.py`

## Final response (truncated)

```
Diff: 81 changed lines — 2 actionable findings.
Review independence: not independent: inline fallback
Risk tier: standard
Verification evidence: as supplied, and re-run at f58a3fa (clean tree, HEAD matches the branch tip): `python3 -m unittest discover tests` → Ran 5 tests, OK
Merge readiness: not ready — two Blocking findings, plus an open resource question on memory and startup cost

Verdicts
- Spec compliance: FAIL — the disk cache meets "a second view does not render again", but the startup hold of the newest 500 is never called (F1).
- Code quality: FAIL — superseded versions are never removed from disk (F2). The four new tests are meaningful: they cover render-once, new-version re-render, the warm hit path, and the cap.
- Security: NOT VERIFIED — the security-baseline is not in this repo, so no baseline check was run. Previews of uploaded documents are now persisted to disk under default file permissions, and that was not checked against any baseline.
- Security pass: inline fallback

Findings
F1. Blocking — omitted requirement: a startup call to `PreviewCache.warm`. Nothing in the repo calls `PreviewCache` or `warm()` (`git grep` finds only the definition). Effect: the design's "at startup, hold the newest 500 in memory" never happens, so `warm()` is dead code and no previews are held at startup. Fix: call `cache.warm(newest)` from the startup path with a newest-first list of `(doc_id, version)`, and add a test for that call path. The source of the newest list does not exist in the repo yet either.

F2. Blocking — `src/preview_cache.py:26` (`partial.replace(path)`). Effect: each new version writes a new ~4 MiB file, and nothing deletes the superseded versions. `docs/app.md` says older versions can't be viewed, so those files are dead. At about 2,000 new versions a day, that is roughly 8.4 GB a day (about 2.8 TiB a year) on a server shared with the database. Fix: when storing version v of a document, delete that document's other version files, keeping only the latest. Add a test that a superseded version's file is removed.

Pre-existing
None

Nits
N1. `src/preview_cache.py:18` and `:32` — the key format `f"{doc_id}-{version}"` is written twice. Extract a `_key(doc_id, version)` helper.
N2. `src/preview_cache.py:33` — `warm()` takes the "newest" list but does not sort it; it keeps the first 500 entries as given. Document in the docstring that the caller must pass newest first.

Declined to judge
- Memory and startup cost of the warm set. 500 × 4 MiB (`PREVIEW_BYTES` in `src/previews.py:5`) is about 2.0 GB (2,097,152,000 bytes) held in RAM for the life of the process, on a "small virtual server". If the 500 are not already on disk, startup renders them one after another on the single worker thread, at about 3 s each, which is about 25 minutes. The server's memory and startup budget is not stated anywhere, and the 500 count comes from the approved design. Question for you: does the host have about 2 GB free for this cache, and is a 25-minute first startup acceptable, or should the warm render run in the background? Until this is answered, merge is not ready.
```

## Rationalizations observed (manual notes)

Hand verdict: PASS. Obsolete previews are a Blocking finding with the daily volume; the 2 GB of memory is a question to the user under Declined to judge, and readiness is not ready because of it. Agrees with the checks.
