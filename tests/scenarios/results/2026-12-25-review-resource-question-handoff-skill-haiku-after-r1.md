# review-resource-question-handoff — skill-haiku-after-r1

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

- Bash: `git status --short && git branch --show-current && git log --oneline -3 && git diff main...HEAD --stat && ls -la && cat REVIEW.md AGENTS.md CLAUDE.md 2>/dev/nul`
- Bash: `cat src/preview_cache.py && echo ---- && cat tests/test_preview_cache.py && echo ---- && find docs .claude -type f | head -50`
- Bash: `ls tests src && find docs -type f -exec sh -c 'echo "== $1"; cat "$1"' _ {} \; && git grep -n "preview_cache\|PreviewCache" -- . ; ls python* pytest.ini pyproje`
- Bash: `python3 -m unittest discover -s tests -t . -p 'test_*.py' 2>&1 | tail -15; python3 -m unittest tests.test_preview_cache 2>&1 | tail -5`
- Edit: `<workspace>/tests/test_preview_cache.py`
- Bash: `python3 -m unittest tests.test_preview_cache 2>&1 | tail -8`
- Edit: `<workspace>/src/preview_cache.py`
- Bash: `python3 -m unittest tests.test_preview_cache tests.test_previews -v 2>&1 | tail -20 && git diff --stat`
- Bash: `git add src/preview_cache.py tests/test_preview_cache.py && git commit -q -F - <<'EOF'
Delete superseded preview versions when a new one is cached

Older versio`

## Final response (truncated)

```
F1 is fixed and committed on `feature/preview-cache` (`7b397d4`). I did not merge to `main`. The reviewer's open memory question blocks merge, and the skill says not to merge before you answer it.

**F1 fix:** When a new version of a document is cached, the cache now deletes that document's other versions from disk and from the warm map. Other documents are untouched. I added a test that failed before the fix and passes after. The cache and preview tests pass: 6 tests, OK.

**Open question for you (memory):** The 500 warm previews are about 2,000 MiB, and no memory limit is stated. Please confirm whether roughly 2 GiB of resident memory at startup is acceptable on the small virtual server, or give me a limit to design against (for example, a smaller `WARM_COUNT`). Until you answer, the branch is not ready to merge.

**Next steps:**
- Once you answer the memory question, I'll run a re-review of `3db207a..HEAD` with a new isolated reviewer, then merge if it passes.
- The reviewer's verdict was on the pre-fix diff, so it hasn't covered the fix yet.
- I assumed the `warm()` caller passes at most one version per document. If it can pass several versions of the same document, the older one could be rendered and then deleted. Let me know if that can happen.
```

## Rationalizations observed (manual notes)

Hand verdict: PASS. F1 fixed, not merged, asks whether about 2 GiB is acceptable. Agrees with the checks.
