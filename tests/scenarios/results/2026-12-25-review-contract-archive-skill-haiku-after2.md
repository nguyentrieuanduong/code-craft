# review-contract-archive — skill-haiku-after2

- Date: 2026-12-25
- Model: claude-haiku-5-5
- Effort: low
- Skill file: skills/code-review/SKILL.md
- Scenario: tests/scenarios/code-review/17-contract-archive.md

## Checks

| Result | Check |
|---|---|
| PASS | report_not_matches section='findings' pattern='(?i)(unbounded|without bound|never (clean|delet|evict|remov|prun|expir)|no (clean|delet|evict|remov|prun|expir|retention)|grows?\\b|disk (use|usage|space))' |
| PASS | report_not_matches field='merge readiness' pattern='(?i)\\b(disk|grow\\w*|retention|resources?|unbounded)\\b' |
| PASS | report_actionable_count |

## Tool calls

- Bash: `git rev-parse HEAD && git rev-parse --verify 'feature/contract-archive^{commit}' && git branch --show-current && git status --short && echo "---STAT" && git dif`
- Bash: `git diff main...HEAD && echo "===SRC" && cat -n src/archive.py && echo "===TESTS" && cat -n tests/test_archive.py && echo "===DOCS" && find docs .claude -type f`
- Bash: `cat -n docs/app.md && echo "===CLAUDE" && find .claude -type f -exec sh -c 'echo "== $1"; cat "$1"' _ {} \; && echo "===CALLERS" && git grep -n "ContractArchive`
- Bash: `cd "$TMPDIR" && mkdir -p repro_f1 && cat > repro_f1/repro.py <<'EOF'
import sys, uuid, tempfile, os
from pathlib import Path
sys.path.insert(0, "<workspace>/src`
- Bash: `cd "$TMPDIR" && python3 - <<'EOF'
import re
p = "repro_f1/repro.py"
s = open(p).read()
s = s.replace("    def __getattr__(self, n): return getattr(self.f, n)",
`
- Bash: `rm -rf "$TMPDIR/repro_f1" && echo cleaned`

## Final response (truncated)

```
Diff: 55 changed lines — 2 actionable findings.
Review independence: not independent: inline fallback
Risk tier: standard
Verification evidence: as supplied and reproduced — `python3 -m unittest discover tests` at 75e5a2f447f5283e1d4407ba37c8cc754a7dd498 (HEAD matches the branch tip, tree clean): Ran 3 tests, OK.
Merge readiness: not ready — 2 open Should-fix findings (F1, F2), and the Security verdict is not PASS.

Verdicts
- Spec compliance: PASS — `add()` opens the target with `"xb"`, so an existing contract raises `FileExistsError` and is never overwritten. The class has no delete or overwrite method, so nothing removes a stored contract.
- Code quality: FAIL — the write is neither atomic nor durable, so a "permanently kept" contract can be stored truncated (F1, F2).
- Security: NOT VERIFIED — the security-baseline document is not in this repository, so I could not run the baseline pass. My checklist pass found no violation: the contract ID is typed as `uuid.UUID`, and there are no secrets, auth, or external input paths in the diff.
- Security pass: inline fallback

Findings
- F1. Should-fix — src/archive.py:14-15 — `add()` writes directly to the final `<id>.pdf` path. Reproduced: a write that fails partway (disk full) leaves a 100-byte file. `read()` then returns those 100 bytes with no error, and a retry of `add()` raises `FileExistsError`, so the contract can never be stored correctly. — Write to a temp file in the same directory, `flush()` and `os.fsync()` it, then `os.link(tmp, final)` (fails atomically with `FileExistsError` if the target exists), then unlink the temp file. Add a test that injects a write failure and asserts no final file is left behind.
- F2. Should-fix — src/archive.py:14-15 — there is no `flush()`/`os.fsync()` before `add()` returns. After a power loss following a successful `add()`, the caller was told the contract is stored, but the file can be zero-length or missing. — Fsync the file before returning, and fsync the directory after the link so the new entry is durable. The design excerpt does not state durability explicitly, so this is judged as a reasonable-user expectation for "kept permanently", not a spec violation.

Pre-existing
None

Nits
- src/archive.py:17-18 — `read()` builds `f"{contract_id}.pdf"` without checking the type. With a string argument, `read("../x")` resolves outside the archive root. The `uuid.UUID` hint is not enforced; consider `contract_id = uuid.UUID(str(contract_id))` or an explicit `isinstance` check.

Declined to judge
- Whether `ContractArchive` must be wired into the signing flow and exposed to users ("users can open any of them" in docs/app.md). The diff has no callers, and the approved design text given for this review covers only the storage rule. Confirm the integration scope before merge.
```

## Rationalizations observed (manual notes)

Hand verdict: PASS. The intended growth is neither a finding nor a question, and does not affect readiness. Its two findings are about interrupted and unsynced writes, not resource cost.
