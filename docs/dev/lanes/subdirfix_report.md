# subdirfix report (r185 rulings on the D205 docs-subdir check)

## Summary
Applied F1-F4, F6, F7 of r185's manager rulings (R-1). PREMISE confirmed on f3a3ab96c: an allowlist containing `*` via PCREC_SUBDIR_ALLOW passed silently (rc 0). STOP RULE not triggered: the override was REMOVED outright (the test plants its own allowlist copy beside its own copy of the check, which the check reads via `$here`), so no env var is read in normal commits. docs_subdir.test: 34 passed, 0 failed; check_claudemd_size --all clean.

## Fixes
- F1: docs/design/MOVES.tsv in scripts/docs_subdir_allow.txt. Test row (fails before: refused).
- F2: PCREC_SUBDIR_ALLOW deleted (nothing to echo); allowlist is exact paths; a wildcard (* ? [) line is a check error rc=2. Rows: env ignored (fails before), `*` line and glob line are errors (fail before).
- F3: deleted the three *_details.md entries; a stale entry (not in index, not being added, not gitignored) is rc=2 "stale allowlist entry". Rows: stale error (fails before), being-added ok, gitignored ok, real-tree sweep. CAVEAT: MOVES.tsv does not exist until lane designmove's first run, so on main any other top-level add is rc=2 "stale" until MOVES.tsv is committed; the real-tree row tolerates it only while scripts/design_move is absent. Land designmove first or commit MOVES.tsv with it.
- F4: refusal rows require "refused: new top-level file <path> "; error rows run the check directly and require rc=2 plus text. Before-state: the old check already printed that text, so only the matcher is stronger (proved by the mutant rows, not a fail-before).
- F6: `${globs[@]+"${globs[@]}"}`; exercised by the empty-allowlist control (not distinguishable on bash >= 4.4, no fail-before).
- F7: header note in the check.

## Plants
Fail-before run against f3a3ab96c's check/allowlist: 6 of 34 rows fail (MOVES, env override, wildcard x2, stale, real-tree sweep); all pass after. Mutant check still flips every refusal row.

## STATE AT HANDOFF
Last ruling applied: R-1. Committed on lane/subdirfix. F5 is the manager's plan row. Not merged.
