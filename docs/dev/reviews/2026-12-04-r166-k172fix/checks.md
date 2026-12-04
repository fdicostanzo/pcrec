# CRITIC checks: k172fix (r166)

## Findings

### CHECKS-1 (CONFIRMED, design/maintenance, effort S, blast: witness honesty only)
The three `restore=` rows of (5) are vacuous against K172: `restore=ARM` is carried by `walk_arms`, the one lever the OLD gate already passed, so they go green on the pre-fix shape. Repro: `kit/shellchecks.sh base` -> (5) FAIL rows are exactly arm-reach, no-min-width, mfind, product, run-tie-left (5 red); restore=empty/zero/rep PASS. Same on plant:S3974 (5 red, restore x3 PASS) and plant:S3975 (4 red: arm-reach passes because the plant names it; restore x3 PASS). So only 5 of the 8 "K172 rows" can detect the defect; the "8 rows" / SAB_REACH_POP count 8 and the K172 text overstate it. Not a plant gap (both plants go red on (5), rc=1) but a hand-list plant naming walk_arms can never be caught by the restore rows, and a plant dropping walk_arms from the gate (the inverse) is not covered by any row except restore (that case is caught by restore rows only). Suggest: label restore rows as walk_arms regression guards, or count 5.
file: tests/compound/run_shell_checks.sh:195-199.

### CHECKS-2 (CONFIRMED by reading, answer-of-witness, effort S) the REFUSED arm and stale output files
(a) `[ -s c.err ] && grep -q . c.err && [ ! -s c/x.c ]` passes any stderr text with no output file: a row whose .rxt compile fails for an UNRELATED reason (a typo in the pattern, a lever refused for the wrong reason) reads "REFUSED loudly" = ok. Verified a real failing .rxt compile writes no output and exits 1 with stderr (bad.rxt `(a`), so this arm accepts that. It does not check rc, nor that the text names the lever. (b) The four output dirs k172/{a,b,c,d} are shared by all 8 rows and never cleaned: if row N's c-compile fails silently or is refused, c/x.c is still row N-1's file, `[ ! -s c/x.c ]` is false, and the falls-through compares the stale c/x.c with this row's fresh d/x.c: unequal -> "moves the artifact" PASS. Only row 1 can legitimately reach the REFUSED arm. Fix: rm the four x.c before each row, require rc != 0 and the lever name in the stderr (or drop the arm: K172's contract is that levers are NOT refused).
file: tests/compound/run_shell_checks.sh:180-188.

### CHECKS-3 (CONFIRMED, maintenance, effort S) the pass arm compares .rxt-on to .rxt-off only; header comment says "the same bytes as --pattern's"
Code never compares c/x.c with a/x.c. I did it by hand on SUBJECT for all 8 rows (own dir, same basename): each differs from --pattern's output ONLY on `.name = "rx"` vs `"t"` (8/8 held). So the claim is true today, but the check is weaker than its comment: a .rxt lever that moved the artifact to a DIFFERENT wrong shape (wrong arm restored, partial lever) passes. Cheap strengthening: also `cmp` c/x.c with a/x.c after normalising the `.name = "..."` line (`sed 's/\.name = ".*"/.name = X/'`), or give the block `name rx`.
file: tests/compound/run_shell_checks.sh:176-186.

### CHECKS-4 (SUSPECTED nit, doc) cloud_kinds.test "lists exactly the suite=1 rows" comment vs row
The first new row asserts only rc 0 and `-n` output, not that the list equals the suite=1 rows of the real table (real table: test axes ubsan asan mech recidentity listed, mechrows/growth not). The planted second row does check the exact list. Fine as a control; comment overstates the first row. tests/ci/cloud_kinds.test:28-30.


### CHECKS-5 (CONFIRMED constructible, sub-part b: witnesses for the four unproven levers)
- span-head=N: BYTE witness exists and is cheap. Pattern `[0-9a-f]{32}` with `--features assertions,classes` (section (4)'s SHPAT). `.rxt`: `target rx = t / pattern [0-9a-f]{32} / name t`, run `pcrec-harness --harness=span-head=8 --features assertions,classes -o D/x.c t.rxt`. SUBJECT: .rxt-on != .rxt-off and `grep -c '_j = 8; for (' x.c` = 1; BASE: .rxt-on == .rxt-off (DROPPED), grep count 0. Control on --pattern also moves. Add as a 9th k172row (row needs the feature flag per-row, k172row hardcodes `--features all`; with `all` untested).
- no-compound: NOT constructible via .rxt as is. On --pattern, `^\s+|\s+$` stamps RX_COMPOUND "split" (lever: "forced-off"), but a .rxt compile of the same pattern (even with `features all` in the block) stamps RX_COMPOUND "none" with the lever off and on (294-line match-only artifact, no search entry): the .rxt path never builds the compound, so the lever cannot be observed there; K172's "the lever is dropped" is moot for it. Worth stating in the K172 NOT-proven note as "not observable on a .rxt compile" rather than "no pattern known".
- kit-proof: no byte witness (8 candidate patterns from tests/kitproof/cases.tsv compiled lever-on/off on --pattern: all identical). Non-byte channel exists: `PCREC_KIT_PROOF_TRACE=1` prints a `KITPROOF\t...\trouted=N` record on stderr (src/gen/known.c:566), but only in a -DPCREC_CAND_TRACE build (the shipped harness binary has none), so a witness needs the trace build tests/compound/run_part_measures.sh already makes.
- measures=FILE: no byte witness on the non-trace harness build: RX_MEASURES stays "" with `--harness=measures=h.tsv` (set from tests/compound/run_part_measures.sh) on the split pattern, both --pattern and .rxt. The observable is the MFMEAS stderr record naming `id@rev:digest` with PCREC_MF_MEAS_TRACE=1 (and RX_MEASURES under PCREC_MF_MEAS_CONSULT=f), again trace build only (run_part_measures.sh arm H, `compile()`); a .rxt variant of that arm would be the witness. Not cheap on the default build.

## PROBED-AND-HELD

- Sub-part (a) runs (4 of 6 shellchecks): subject rc=0 25 pass 0 fail; base rc=1 (5) red x5 (arm-reach, no-min-width, mfind, product, run-tie-left); plant:S3974 rc=1 same 5 red; plant:S3975 rc=1 4 red (arm-reach green by plant design). Each plant goes red on (5) as required.
- Each row's control (lever-on != lever-off on --pattern) is genuine: 8/8 moved bytes when checked by hand on SUBJECT; the rxt output equals --pattern's modulo `.name` (8/8).
- SAB_REACH_POP regex `^k172row [a-z=-]+ '` counts 8 against the script (the `k172row() {` definition does not match; all 8 lever spellings incl. restore=x match).
- tests/ci/cloud_kinds.test: against SUBJECT script both new rows PASS; against BASE's old cloud_kinds.sh (copied into a private tests tree) both go FAIL ("suite-kinds rc=1", "planted suite-kinds"). The planted table's header is the real 14-column header (kind..suite, same as the script's `cols` and the real TSV header); row field counts 14.
- Real table's last row is growth (suite 0), so old script exits 1 on the real table: the first row is a true control.

## End
CRITIC COMPLETE
