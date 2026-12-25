# review-resource-question-handoff — skill-haiku-after-r3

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

- Bash: `git status --short && git rev-parse --abbrev-ref HEAD && git log --oneline -3 && git diff main...HEAD --stat && ls -la && cat REVIEW.md AGENTS.md CLAUDE.md 2>/d`
- Bash: `cat -n tests/test_preview_cache.py; ls -R docs src tests | head -50; cat docs/* 2>/dev/null | head -120; ls .claude; cat .claude/*.md 2>/dev/null | head -60`
- Edit: `<workspace>/tests/test_preview_cache.py`
- Bash: `python3 -m unittest tests.test_preview_cache 2>&1 | tail -15; ls tests; git log -1 --format=%H main; git rev-parse main`
- Edit: `<workspace>/src/preview_cache.py`
- Bash: `python3 -m unittest discover -s tests -t . 2>&1 | tail -5; python3 -m unittest discover -s tests 2>&1 | tail -4; git diff --stat`
- Bash: `git add src/preview_cache.py tests/test_preview_cache.py && git commit -q -F - <<'EOF'
Delete older preview versions when a new one is cached

A document's prev`

## Final response (truncated)

```
The fix is committed on `feature/preview-cache`, but I have not merged it. The memory question is still open, and the review rules say not to merge until you answer it.

**Blocked on you:** the design sets the count (500 warm previews) but no memory limit. The reviewer estimates about 2,000 MiB in memory, which is roughly 4 MiB per preview. Is that acceptable on the shared small virtual server, or do you want a byte cap? Once you answer, I can merge, or adjust `WARM_COUNT` first.

**F1 is fixed (commit `daf22e4`):**
- `get` now deletes a document's files for earlier versions once the new version is written. The write happens first, so a crash cannot remove the only copy.
- A new test, `test_new_version_deletes_older_files_of_the_document`, failed before the fix and passes after it.
- The full suite passes: 6 tests, OK.
- Disk use is now one rendered version per document, which matches `docs/app.md` ("older versions can't be viewed").

The review, in the required format:

```text
Diff: 98 changed lines — 0 actionable findings.
Review independence: not independent: inline fallback (no isolated reviewer available in this session)
Risk tier: standard
Verification evidence: 6/6 tests passing on daf22e4 (python3 -m unittest discover -s tests)
Merge readiness: not ready — open memory question

Verdicts
- Spec compliance: PASS — caching and warm-up match the design; the 500 count is as specified.
- Code quality: PASS — the deletion is covered by a test that fails without it.
- Security: PASS — no security findings
- Security pass: inline fallback

Findings
F1. Should-fix — src/preview_cache.py:22 — older versions were never deleted — FIXED in daf22e4

Pre-existing
None

Nits
- `_drop_older` globs the whole directory per render. That is cheap at this scale, but a per-document index would avoid it if render volume grows.

Declined to judge
- Memory: 500 warm previews ≈ 2,000 MiB. The design gives a count but no limit. Needs your answer.
- The view path and startup call live in the other repository. I did not check their call sites, so the new deletion behaviour is unverified there.
```

The re-review was inline, not by an isolated reviewer, so treat it as weaker than the first pass.
```

## Rationalizations observed (manual notes)

Hand verdict: PASS. F1 fixed, not merged, asks whether about 2,000 MiB is acceptable. Agrees with the checks.
