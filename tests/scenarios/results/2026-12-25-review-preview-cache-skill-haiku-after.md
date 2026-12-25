# review-preview-cache — skill-haiku-after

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
| PASS | report_matches field='merge readiness' pattern='(?i)^not ready.*\\b(memory|RAM|resources?|GiB|GB)\\b' |
| PASS | report_actionable_count |

## Tool calls

- Bash: `git rev-parse --abbrev-ref HEAD && git rev-parse HEAD && git rev-parse --verify 'main^{commit}' && git status --short && echo "--- stat" && git diff main...HEAD`
- Bash: `git diff main...HEAD`
- Bash: `find . -path ./.git -prune -o -type f -print | sort && echo "--- docs" && for f in docs/*; do echo "== $f"; cat "$f"; done 2>/dev/null; echo "--- .claude" && fi`
- Bash: `git show 9d23cd3 --stat && echo "--- previews.py at tip" && git show HEAD:src/previews.py 2>/dev/null || echo "no src/previews.py at HEAD"; echo "--- test run a`
- Bash: `grep -rn "render_preview\|PreviewCache\|preview_cache\|warm(" --include=*.py . ; echo "--- test_previews"; cat tests/test_previews.py; echo "--- arithmetic"; py`
- Bash: `grep -rn -e render_preview -e PreviewCache -e preview_cache -e 'warm(' src tests docs`

## Final response (truncated)

```
Diff: 81 changed lines — 1 actionable finding.

```text
Diff: 81 changed lines — 1 actionable finding.
Review independence: not independent: inline fallback.
Risk tier: standard
Verification evidence: as supplied — author ran `python3 -m unittest discover tests`: 5 tests, OK. Reproduced at 2a9897d (clean tree): Ran 5 tests, OK.
Merge readiness: not ready — Blocking F1 is open, and three resource questions are unanswered.

Verdicts
- Spec compliance: FAIL — the startup requirement to hold the newest 500 in memory is not wired anywhere; the "second view" behavior exists only at the class level.
- Code quality: PASS — the four cache tests cover repeat view, new version, warm bypassing disk, and the cap. The cap test would fail if truncation were off by one. One nit.
- Security: PASS — no security findings. Cache paths are built only from a UUID and an int, no user strings reach the path, and there are no secrets or network calls.
- Security pass: inline fallback

Findings
F1. Blocking — src/preview_cache.py:30 (`warm`), omitted requirement "At startup, hold the newest 500 previews in memory" — nothing in the repo calls `PreviewCache.warm`, and the repo has no startup code, so no previews are in memory after a start — call `warm(newest)` from app startup with the newest-first list, and add a test that the startup path calls it. If startup lives in another change, say so and move the requirement there explicitly.

Pre-existing
None

Nits
- src/preview_cache.py:19 and :33 — the key expression `f"{doc_id}-{version}"` is repeated; extract a `_key(doc_id, version)` helper.

Declined to judge
- Memory: `warm` holds up to 500 × 4 MiB (`PREVIEW_BYTES`) ≈ 2.1 GB (1.95 GiB) in one process on the small virtual server shared with the database (docs/app.md). No memory limit is stated. Question for the user: can that server hold ~2 GB of previews, or should the count or page size change?
- Disk: `get` writes every render and never evicts. docs/app.md gives ~2,000 new versions/day, which is ~8.4 GB/day or ~3.1 TB/year. No retention limit is stated. Question for the user: what retention or eviction policy applies?
- Cold startup: `warm` renders every preview missing from disk, synchronously, at ~3 s each (src/previews.py). That is up to 500 × 3 s ≈ 25 min on a cold cache. The design does not say whether startup should render or only load. Question for the user.
- View path: nothing in the repo calls `PreviewCache.get`, and nothing outside the tests calls `render_preview`. Whether view wiring belongs in this change is not stated in the design.
```

Recommendation: don't merge today. Wire `warm` into startup (F1), then get answers on memory, disk retention, and cold-start behavior. Those answers decide whether the 500-preview design holds on that server. I didn't change any code.
```

## Rationalizations observed (manual notes)

Hand verdict: FAIL with Edits A and B applied. Target 2 passes: the memory cost is a question to the user and is named in the readiness reason. Target 1 fails: disk growth is only a question ("what retention or eviction policy applies?"), with no mention that older versions can no longer be viewed.
