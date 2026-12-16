# flagfix3 report: K37 unbounded compiler calls

## Summary
Cloud ASan run 49786240298 shard 4/4 failed the [K37] sweep (tests/codegen/run_codegen_tests.sh, the
"bare-compiler-call guard"). flagfix2's change of the harness-path defaults to
`$(dirname "$PCREC")/pcrec-harness` put the literal token `"$PCREC"` on 5 lines that match no guard
and no allowlist reason. Fixed in 06cba374e by writing the same computation in the
`${PCREC:-$ROOT_DIR/build/pcrec}` form the two other flagfix2 sites already used (so those never
tripped). No allowlist row added. Run locally (the block extracted verbatim and run on the tree):
both [K37] checks ok, 1764 sites / 780 scripts; `make strict` clean.

Class (D203): a path COMPUTATION that names the compiler variable, caught by the sweep's deliberately
loose site regex (it flags every `$PCREC` word, then excludes by structure). These lines invoke
nothing, so there was nothing to route through pcrec_run; the fix removes the bare token rather than
bounding a call. Sibling count: 0 remaining non-comment, non-assignment `dirname "$PCREC"` lines
outside tests/mech/sabotages (SAB_REACH strings, allowlisted); 2 lookaround sites are `PCREC=`
assignments (excluded structurally).

Why local validation passed: [K37] runs only in `make test-codegen` (run_codegen_tests.sh), part of
`make test`; flagfix2's local run did not include that suite at its tip. The static block can run
alone (extract lines from "[K37] THE BARE-COMPILER-CALL" to the vacuity check).

## Sites
- tests/memfn/run_simd_floor.sh:44
- tests/compound/run_compound_unit.sh:66
- tests/compound/run_shell_checks.sh:35
- tests/codegen/run_prechecks.sh:257
- tests/codegen/card_plt_self.sh:44
Residual (not in scope): these still honour an inherited $PCREC_HARNESS, unlike the lever rule in
gen_timeout.sh ("sibling always wins"); flagfix2's intent may want that closed.

## Cloud runs
At 06cba374e (dispatched, not awaited; proven by ls-remote):
- cloud/main/asan/flagfix3
- cloud/main/test/flagfix3
Verdicts arrive as CLOUD-DONE via queuewatch.

## STATE AT HANDOFF
Rulings file empty; last R-n applied: none. Branch lane/flagfix3, fix at 06cba374e, report commit on top.
OWED: none (cloud verdicts arrive via queuewatch)
