# qkeyfix report

## Summary
Defect class: job keys read in one form only (short OWNER-REST vs full PRIO-OWNER-REST). Fixed at the class level in scripts/boxqueue with one normaliser, `norm_key`, used by every subcommand that takes a key. No on-disk format or running-job semantics changed.

## Fix
`norm_key` (scripts/boxqueue, next to `key_of`) reduces a full key to the short one; `cmd_state`, `cmd_after`, `cmd_retry`, `cmd_cancel` call it first (the only four subcommands taking a KEY; dispatch at the bottom). Readers of job keys and dispositions:
- boxqueue state/after/retry/cancel: FIXED (norm_key).
- scripts/lanecheck (asks `boxqueue state KEY` with the deliver file's full key): FIXED by the above, no change needed (the false "not in the box queue" came from `state`).
- a job's `--ready` chain (`boxqueue after FULLKEY`): FIXED by the above; a finished green job gives 0, cancelled 77, cancelled-then-requeued waits 75, unknown 1.
- internal key_of/find_pending/find_running/latest_end users: already short-key only, fed only normalised or internally derived keys; unchanged.
- queuewatch, queuemon, monread, boxlock: build done/failed/pending paths from full job NAMES from the queue itself, never from caller-typed keys; unchanged. No other script calls boxqueue state/after/retry/cancel (grep of scripts/).
Header usage line in scripts/boxqueue notes both forms; no scripts/CLAUDE.md or INDEX.md usage line changed.

## Tests
scripts/tests/boxqueue.test case 33 (10 checks): state full+short, cancel full, retry full, after on cancelled-then-requeued, cancel short, after on cancelled (77 both forms), retry short, after on a done green job (0 both forms), unknown key (1), `--ready` chain on a full key of a finished job runs. Whole file: 191 passed, 0 failed. Suites covering scripts/: `make test` includes tests/boxqueue.test via the scripts tests; lanecheck.test unaffected (lanecheck unchanged).

## STATE AT HANDOFF
OWED: none. Rulings file: no entries. Validation complete. The live runner reads the main tree; the fix lands by merge.
