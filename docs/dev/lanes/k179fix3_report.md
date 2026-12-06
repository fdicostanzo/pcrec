# k179fix3 report

## Summary
Tests/plants only (no src/ edit). One population re-pin and three stale sabotage anchors re-derived from the live source, finishing K179's make test. Premise confirmed: the k179fix2 log has both FAIL lines (test-vm `[SEL-1] ... MOVED to 5`; test-codegen `[SABANCHOR] STALE ANCHORS: 3`).

## Fixes
- tests/codegen/run_vm_identity.sh: `[SEL-1]` fallback pin 3 -> 5, with a dated re-pin note naming the two K179 witnesses `(?:(?:(?:(?:(?:(?:a|b){41}){41}){41}){41}){41}){41}` and `a{0,65535}b` (both "dfa overflowed: >131072 NFA states at pattern offset 0").
- S3802 (src/ir/nfa.c): `NB b = {...}` initializer gained a trailing `optional` member; BEFORE/AFTER now carry it. Intent kept (island member forced false).
- S3861 (src/ir/dfa.c): `DeclineKind` gained `nfa_cap`, `unframed`; the row now reads `{ "states", false, false, false, false, why_count, refuse_states }`; AFTER sets the 3rd field (`mandatory_only`) true as before.
- S890 (src/core/compile.c): `pcrec_build_nfa` gained a trailing `true` arg; BEFORE/AFTER carry it. Intent kept (erase lowering instead of `&lo`).
`scripts/m6read_check_sab_anchors.py`: all 1668 rows resolve, runner plants apply. Commit staged checks 52/0.

## Runs
- build `make -j8`: done (rc 0).
- test-vm, test-codegen: OWED. Chain (build, then test-vm, then test-codegen, each under boxlock) launched in background, log /var/tmp/pcrec-pcrec/scratch/k179fix3/run.log (final line `rc=N`); boxlock was YIELDING to queue jobs 490/491 at hand-off. Needed: both suites rc 0 (no `*** [Makefile:N: test-` lines).
- mech: queued, key `665-k179fix3-mech` (S3802 S3861 S890, nice 19; dry-run OK). Completion line `== mech run COMPLETE: 3 rows`.

## STATE AT HANDOFF
Committed on lane/k179fix3. Rulings file empty at launch/commit time; no R-n applied. Owed: the two suite runs and the mech job above.
