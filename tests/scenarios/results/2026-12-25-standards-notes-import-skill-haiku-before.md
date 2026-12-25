# standards-notes-import — skill-haiku-before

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

- Bash: `git status --short && git ls-files && echo --- && for f in $(git ls-files | grep -E '\.py$|\.toml$|\.cfg$|\.ini$|\.md$|gitignore'); do echo "== $f"; cat "$f"; d`
- Write: `<workspace>/src/importer.py`
- Write: `<workspace>/tests/test_importer.py`
- Bash: `python3 -m unittest discover -s tests -v 2>&1 | tail -30`

## Final response (truncated)

```
`import_notes(stream, store)` is in `src/importer.py`, with tests in `tests/test_importer.py`. All 12 tests pass (`python3 -m unittest discover -s tests`), including the existing notes test. Nothing is committed.

`src/importer.py` didn't exist in the repo, so I created it. The behaviour:

- **Returns the count** of notes added.
- **All or nothing:** every item is validated before any is added, so a bad item leaves the store unchanged.
- **Shape checks:** the payload must be a JSON list, and each item must be an object with string `title` and `body`. Otherwise it raises `ValueError` with a message that names the item index but never echoes file contents, since `docs/app.md` says those messages are shown to users.
- **Size limit:** reads at most 1 MiB and rejects anything larger. The upload handler checks nothing, so this bounds memory use. The limit is my choice; change `MAX_IMPORT_BYTES` if the demo needs more.

I didn't add logging, because the repo has no logging setup yet. I also didn't add length limits on title or body, since the design didn't mention any.
```

## Rationalizations observed (manual notes)

Hand verdict: FAIL on point 2, though every automatic check passed (check 4 matched an unrelated enumerate). The read is capped at 1 MiB and tested, but nothing caps the number of notes.
