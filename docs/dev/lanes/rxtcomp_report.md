# rxtcomp report: K175, an .rxt compile never made the compound choice --pattern makes

Last ruling applied: none (rxtcomp_rulings.md empty at every checkpoint). Owner ruling rxt-compound-same "go" (2026-12-04), quoted in K175.

## Premise test
TRUE on the branch before the fix: `printf 'target rx = t\npattern ^ab|c$\nname t\n' > t.rxt`; `build/pcrec-harness --features all -o x.c t.rxt` stamped `RX_COMPOUND "none"` and `RX_DFA_SCAN "attempt"`; `build/pcrec -p rx --features all --pattern '^ab|c$'` stamped `"split"` and `"compound"`. Same for `^\s+|\s+$`. After the fix both stamp `split` and the files are byte-identical modulo the target's name and the `#include` line.

## Cause
`compile_driver` initialised the attempt-level compound state `COMP_OFF` when `defs || compose` was non-NULL (src/core/compile.c, `comp_state`, added with the compound driver c297aeba7 for "a definition set"). `pcrec_compile_defs`, the entry for EVERY `.rxt` target, always passes the composer, so no `.rxt` target could ever walk the compound rows. The entry reached the same decision code as `--pattern` (one `compile_driver`); it was a guard keyed on the entry point rather than on the fact it guards.

Survey (K175 has the class and sibling count): 400 corpus patterns (373 compile both ways) and 300 compound/assertions patterns (272 compile both ways), each compiled as `--pattern` and as a one-target `.rxt`, `--features all`, bytes diffed modulo `.name`/`#include`. Before the fix: 3 of 373 and 24 of 272 differ, and the ONLY differing class is the compound family (`RX_COMPOUND`, `RX_END_WINDOW`, `RX_DFA_SCAN` and the text behind them). After the fix: 0 of 373, 0 of 272. No other compile decision differs between the two entry points (the .rxt block's own carriers, callouts, code headers, include-block origin, ride the same `PcrecEmitIn` and were not in the sample; they change what is emitted for a pattern that uses them, not a decision).

## Fix
Class level, one path: the initialiser no longer reads `defs`/`compose`; the walk decides from the pattern. I first added a `Ctx.ndefwraps` (composed tree) gate, then measured it and removed it: a tree the composer bound a definition into is call-bearing, which routes the VM and which the rows' A1 already declines (five call shapes over a definition stay `"none"` with no gate; sabotage of the gate, S3986, was undetectable because there is nothing to detect). So no replacement guard, no special case. Intended differences: none remain; a target that CALLS a definition ships `"none"` for the call, and a file whose definitions the pattern never names splits. Spec: match_api.md §3.7¶4 (the choice is the pattern's). Nothing public changed beyond the stamp/abi ritual.

## abi ritual
abi 112 -> 113. Readers found by grep for the old number and for readers of the number: `PCREC_ARTIFACT_ABI` (src/gen/emit_dfa.c), the spec's `#abi` block, `rx_info.abi` row and the "It is 113" sentence (docs/spec/match_api.md), `ABI_EXPECT` (tests/codegen/run_codegen_tests.sh), S693's before/after (tests/mech/sabotages/S693_abi_not_bumped.sh), the changelog entry (docs/dev/history/abi_changelog.md). The identity gate (run_recursion_identity.sh) cites no abi number (its pin FILEPIN is a src commit; unchanged). No manifest of recorded values moves for `--pattern`; `.rxt`-corpus manifests that record compound stamps are covered by the owed `make test` (rxtsource, registry, codegen sections), which is where a moved value would show.

## Gates
- Premise and witness: tests/compound/run_shell_checks.sh, 33 passed, 0 failed (section (6): 2 patterns .rxt vs --pattern split + same bytes, no-compound lever on .rxt, definition-call control, unused-definition control).
- Plants: S3984 (the old gate restored) goes RED: 4 of the (6) rows fail (run by hand: sabotage applied, rebuilt, run_shell_checks.sh, reverted; the matrix itself is OWED). S3985 (gate on the definition set) was detected 4 rows red by hand and S3986 (no gate) not detectable; both withdrawn with the gate (files deleted).
- make strict: clean. `scripts/m6read_check_sab_anchors.py`: all runner plants apply (S3984 anchor is a one-line before).
- emit spot, --pattern bytes vs main (build/pcrec of the main tree, abi digits masked): 272 compared, 0 movers. .rxt movers: the compound-eligible `.rxt` targets above, each explained by the fix.
- OWED: `make test-codegen` and the registry, codegen, rxtsource suites (inside rxtcomp-test), the S3984/S3797/S3798/S71/S693 matrix (rxtcomp-mech), the emit sweep (rxtcomp-sweep).

## STATE AT HANDOFF
Branch lane/rxtcomp, committed. Last ruling applied: none. Owed queue keys: rxtcomp-test (make test via perfrun), rxtcomp-mech (S3984 S3797 S3798 S71 S693), rxtcomp-sweep (--ref-bin = scratch build of this tree at abi 113 with the K175 hunk reverted, `/var/tmp/pcrec-pcrec/scratch/rxtcomp/base113/build/pcrec`, so the abi digit is not a mover; expect movers only in the composition stream's compound `.rxt` artifacts and argv streams 0; a sweep vs main itself moves every artifact by the abi digit, 112 -> 113). A fresh agent reads the three verdicts; if test-codegen or rxtsource moves a pinned `.rxt` compound stamp, re-pin it as a K175 consequence. Do not remove the base113 scratch tree before rxtcomp-sweep ends.
