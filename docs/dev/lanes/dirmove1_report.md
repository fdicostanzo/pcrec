# dirmove1 report ([DESIGN-DIRS] checkers pilot + batch B1)

STATE: stopped (every family refused by scripts/design_move; nothing applied)

## Moves
None applied. Dry runs (scripts/design_move --root worktree, rehearsal on) for every family in scope; the tree is unchanged. Entries re-derived against today's `ls docs/design`: all present (checkers = checkers.md, checkers_arch.md, checkers_d27_extract.md, checkers_model/).

## Gates
No gate run: no move was made, so `make strict` / `make test-codegen` / test-plan-lint have nothing to certify. Dry-run exit codes are in Refusals.

## Owed runs
None. The branch tip equals main (no change), so no make test job was queued.

## Refusals
Dry-run exit code per family (plans in scratch dirmove1/<family>.txt):
- checkers: rc 3 STOP. src/core/limits.def:167 (PCREC_MAX_LOOKAROUND_DFA_CELLS description string) names `docs/design/checkers.md`; that text is limits-dump output (observable, an abi/spec question for the manager).
- kit_notes: rc 3 STOP. src/core/limits.def:187 (`design/cover_cap.md`), src/parse/parse.c:153 (`design/ctx_span.md`); also tests/CLAUDE.md would reach 12293 B (limit 12288).
- backtracking_vm: rc 3 STOP. src/gen/emit_vm.c:9897 (`design/engine_m4.md`); also src/opt/CLAUDE.md would reach 12303 B (limit 12288).
- dfa_engine: rc 3 STOP. src/core/compile.c:1501 (`design/anchored_match_unwrapped.md`).
- literal_scan: rc 5. Generator `python3 -I scripts/doc_census.py --emit` (docs/dev/doc_index/decisions_owners.tsv) fails in rehearsal (doc_census: DONE rc=1).
- inline_c: rc 4, hand edits only (would need --allow-hand): src/core/compile.c:4056 path wrapped across a line, plus ambiguous `memfn/` and glob false positives.
- variables_and_replace: rc 4, hand edits only: docs/dev/upstream_issues.md:1018 wrapped path, src/parse/CLAUDE.md:77 brace glob naming variables_common, glob/ambiguous false positives.
Not run: none skipped other than the above; I did not use --allow-hand (brief). The rc-4 families are probably doable with it (hand list is mostly false positives, one wrapped path each); the manager's call.
