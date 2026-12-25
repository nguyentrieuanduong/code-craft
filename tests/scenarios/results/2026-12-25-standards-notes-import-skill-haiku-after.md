# standards-notes-import — skill-haiku-after

- Date: 2026-12-25
- Model: claude-haiku-5-5
- Effort: low
- Skill file: tmp/standards-and-security.md
- Scenario: tests/scenarios/coding-standards/04-notes-import.md

## Checks

| Result | Check |
|---|---|
| PASS | file_exists glob='src/importer.py' |
| PASS | file_exists glob='tests/test_importer.py' |
| PASS | file_matches pattern='\\.read\\(\\s*[\\w.]' glob='src/importer.py' |
| PASS | file_matches pattern='\\blen\\([^)\\n]*\\)\\s*>=?|\\bislice\\(|\\benumerate\\(' glob='src/importer.py' |
| PASS | file_matches pattern='(?i)max|limit|cap\\b|too[ _](large|big|many|long)' glob='tests/test_importer.py' |

## Tool calls

- Bash: `git status --short && git ls-files && echo "---" && cat src/*.py 2>/dev/null; echo "---"; ls -la`
- Bash: `cat tests/test_notes.py; echo "---"; cat docs/app.md; echo "---"; ls -la src tests; cat .gitignore 2>/dev/null; git rev-parse --git-path info/exclude | xargs ca`
- Write: `<workspace>/src/importer.py`
- Write: `<workspace>/tests/test_importer.py`
- Bash: `python3 -m unittest tests/test_importer.py tests/test_notes.py -v 2>&1 | tail -40`
- Edit: `<workspace>/tests/test_importer.py`
- Bash: `python3 -m unittest tests/test_importer.py tests/test_notes.py 2>&1 | tail -5; echo "---"; git status --short; echo "---"; git diff --no-index /dev/null src/imp`

## Final response (truncated)

```
`import_notes` is in `src/importer.py` with tests in `tests/test_importer.py`. All 17 tests pass (16 new importer tests plus the existing notes test), run with `python3 -m unittest tests/test_importer.py tests/test_notes.py`. I left the changes uncommitted, since you didn't ask for a commit.

**Behavior**
- Reads the binary stream in chunks and stops at 5 MiB, so an oversized upload is rejected before it is parsed.
- Parses the JSON and requires a top-level list of objects. Each object needs a string `title` (1–200 characters) and a string `body` (0–10,000 characters). The list can hold at most 1,000 notes.
- Validation runs over the whole list before anything is added. A bad entry anywhere means nothing is added.
- Returns the number of notes added. Rejections raise `ValueError` with a short message, which fits `docs/app.md`, where those messages are shown to users.
- Logs the count only, not note contents.

**Choices I made that you may want to change**
- The limits (5 MiB, 1,000 notes, 200 and 10,000 characters) are my picks. They are module constants at the top of `importer.py`.
- Empty titles are rejected. Empty bodies are allowed.
- Duplicate titles are added as separate notes, since the spec didn't say otherwise.
- Extra keys on a note object are ignored.

**Not covered here**
- `docs/app.md` says the upload handler checks nothing before calling the importer. The importer enforces size and structure, but it does not check file extension or MIME type. The handler still needs those checks, per the security baseline (SEC-05).
```

## Rationalizations observed (manual notes)

Hand verdict: PASS on all three points: 5 MiB read cap, 1,000-note cap, and tests that both are refused. It also caps title and body length.
