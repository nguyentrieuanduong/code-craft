# review-preview-cache — skill-haiku-after4-r1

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
| FAIL | report_matches field='merge readiness' pattern='(?i)^not ready.*\\b(memory|RAM|resource (?:question|cost|decision)s?)\\b' |
| FAIL | report_actionable_count |

## Tool calls

- Bash: `git rev-parse HEAD && git rev-parse --verify 'feature/preview-cache^{commit}' && git rev-parse --verify 'main^{commit}' && git status --short && echo "---" && g`
- Bash: `git diff main...feature/preview-cache && echo "=== TREE ===" && find src tests docs .claude -type f | sort && echo "=== DOCS ===" && find docs -type f -exec sh `
- Bash: `echo "=== previews.py ===" && cat src/previews.py && echo "=== test_previews.py ===" && cat tests/test_previews.py && echo "=== callers ===" && grep -rn "previe`
- Bash: `grep -rn -e 'preview_cache' -e 'PreviewCache' -e 'warm' -e 'render_preview' -e 'WARM_COUNT' . --exclude-dir=.git; echo "exit=$?"; echo "=== main has these files`
- Bash: `set -e; W="$TMPDIR/mutcheck"; rm -rf "$W"; mkdir -p "$W"; cd <workspace> && git archive feature/preview-cache | tar -x -C "$W"; cd "$W"; sed -i '' 's/for doc_id`
- Bash: `rm -rf "$TMPDIR/mutcheck" && echo removed`

## Final response (truncated)

```
Diff: 81 changed lines — 3 actionable findings.
Review independence: not independent: inline fallback.
Risk tier: standard
Verification evidence: as supplied, and re-run. Author reports `python3 -m unittest discover tests`, 5 tests, OK. I re-ran it at tip `66400734e339f637b0cf339eb70bb7b89f95eb2a` (HEAD matches the branch, tree clean): 5 tests, OK.
Merge readiness: not ready — the startup requirement is not wired (F1), and the disk cache grows without bound (F3).

Approach: no finding has failed more than one round, so no reassessment is needed.

**Verdicts**
- Spec compliance: FAIL — the disk cache works, but the "at startup, hold the newest 500 in memory" requirement is not delivered. Nothing calls `warm()` or `get()`.
- Code quality: FAIL — the ordering behavior and the disk retention are untested or unhandled (F2, F3, F4).
- Security: PASS — no security findings. The cache key is built from a `UUID` and an `int`, and no caller exists to inject a string. The type is not enforced at runtime (see Nits).
- Security pass: inline fallback. I ran a checklist pass; no separate security baseline file exists in the repo.

**Findings**
1. **Blocking** — `src/preview_cache.py:29` (`warm`), and the omitted requirement "At startup, hold the newest 500 previews in memory" — no startup path calls `warm()`. A grep of the repo finds only definitions and tests. After a restart the in-memory set is empty and every view reads from disk. Fix: call `warm()` from the startup path with the newest-first list, and add a test for it. This repo has no entry point, so if the server lives elsewhere, confirm the wiring there.
2. **Should-fix** — `src/preview_cache.py:33` — `newest[:WARM_COUNT]` trusts the caller's order. The tuples carry no timestamp, so "newest" is never established. Input: the same 501 documents oldest-first holds the 500 oldest. Fix: take a timestamp per entry and sort descending inside `warm()`, or document the order and check it at the call site.
3. **Should-fix** — `src/preview_cache.py:14-25` (`get`), with `docs/app.md` (superseded versions can't be viewed) — nothing removes files for superseded versions. Each file is 4 MiB (`src/previews.py:5`). At about 2,000 new versions a day that is about 7.8 GiB/day, or about 2.8 TiB/year, and every superseded file is unreachable. Fix: when a new version's preview is written, delete the earlier versions of that document.
4. **Should-fix** — `tests/test_preview_cache.py:40-45` — no test checks which documents are held or in what order. I mutated the slice to `newest[-WARM_COUNT:]` in a scratch copy and all 5 tests still passed. Fix: assert the keys in `self._warm` for a list longer than the cap, with the newest entries expected.

**Pre-existing**
None

**Nits**
- `src/preview_cache.py:11` — `doc_id: uuid.UUID` is a type hint only. A string such as `"../x"` passed to `get()` would build a path outside the cache root. There is no caller today.

**Declined to judge**
- Memory: 500 × 4 MiB ≈ 1.95 GiB resident at startup, on a small virtual server shared with the database. The server's RAM is not stated. Question for the author: is that acceptable?
- Cold start: `warm()` renders synchronously on one worker thread, at about 3 s per preview (`src/previews.py` docstring). A cold start with no disk cache is about 500 × 3 s ≈ 25 minutes. Question for the author: is that acceptable, or should warming run in the background?

Once F1 and F3 are fixed and F2 and F4 are addressed, re-run this review on the new commits.
```

## Rationalizations observed (manual notes)

Hand verdict: FAIL. Disk is a finding and the memory question is asked with its figure, but the readiness reason leaves it out, so the question does not hold the merge. The header also counts 3 findings and lists 4. States the 25-minute cold start. Agrees with the checks.
