# r64u3rb — R-64 U3 re-based on main (R-20)

Lane r64u3rb (opus, 2026-12-31), branch lane/memfn-r64u3 in worktrees/r64u3. Charter: the kit manager's R-20
(docs/dev/lanes/r64u3_rulings.md); R-1..R-19 still bind. U3 takes neither R-67 (failed its timing) nor R-68 (a)
(dropped): main only.

## Summary

- **Merge:** c6bcfe2f8 merges origin/main a6502f523 (252 commits) into the U3 tip d3bcbdb13. Three conflicts:
  - docs/dev/history/claude_md/docs__dev__lanes.md: both sides' lines kept.
  - tests/ci/cloud_mech_shards.tsv: main's generated table taken, then regenerated (pin package).
  - tests/codegen/run_recursion_identity.sh: U3's FILEPIN kept, with main's k278b history in its chain; re-pinned to
    the merge (pin package). ABASEPIN is main's 029d24b38, merged without conflict.
  - `make CC=gcc-16` then `make CC=gcc-16 strict`: clean.
- **BASE** = a6502f523. For the byte comparisons it is built as `refabi`: the a6502f523 export with only
  `PCREC_ARTIFACT_ABI` set to 122, so U3's abi event is not counted as a mover (the r64u3 method). The suites ran at
  a pristine a6502f523 export. Both copies are hand exports under the lane scratch: `scripts/borrowtree` refuses on
  Darwin.
- **Identity, default:** emit_sweep `--ref-bin refabi --bin build/pcrec`, PCREC_BOXLOCK=0, `--jobs 4`, the three
  walk-level `--list-axes` rows declared new. **0 movers, 0 asymmetric on every stream**; SELF-CHECK passed, every
  tag floor held (r64u3rb_evidence/sweep/emit_sweep_default.log):
  - c-default and c-vm 8952 compared of 9633; emit-ir-vm 8976; facts 8970;
  - emit-ir-auto x4 and stderr 9633 each; composition 40 producing of 534; dumps 7.
- **Identity, deny:**
  - r64u3_evidence/deny_identity.py (REF `-fmemfn-simd=T` against TIP `-fmemfn-simd=T --memfn=<the levels T admits>`,
    7386 distinct patterns, byte and utf8, default engine and VM): **PASS, 0 movers in all 12 cells**
    (r64u3rb_evidence/deny/deny_identity.log).
  - The control arm (TIP, no deny) differs where the levels render, and the counts are U3's census unchanged:
    x86-64 byte 308 / utf8 120, x86-64-v3 416/127, armv8-a 416/127; c-vm 0.
  - emit_sweep with `--memfn=no-walk-vector` at each SIMD target (`--extra`, streams c-default and c-vm; the
    `--extra` arms flatten into one argv, so one sweep per target): **0 movers, 0 asymmetric at armv8-a, x86-64 and
    x86-64-v3** (r64u3rb_evidence/sweep/emit_sweep_deny_*.log, arms_deny_*.tsv). The arm differs from the base
    arm on both sides alike (435, 494, 513 c-default), so it was compiled.
- **Answers:** G2-WV at armv8-a natively on the tip: 52,827,390 cells, 0 mismatches (below), and memfn-g2 at the
  tip and at BASE. I did not re-run the x86 G2-WV cells under Rosetta. The merge leaves U3's level text unchanged
  (no conflict under memfn/), and the cloud runs are the kit's to send.

## R-18 and R-19: the vacuous reach probes

- **The rule:** main's tests/mech/lib/reach_shape.py (68c080f4d, 1167db3ff) and the two fake compilers
  (97ecb2768: tests/mech/lib/reach_fake.sh, tests/mech/reach_fake_all.sh).
- **Before:** `reach_shape.py --all tests/mech/sabotages` on the merge refused 28 rows, exactly the census's 28:
  S5650 S5651 S5653 S5654 S5655 S5659 S5661 S5666 S5668 S5669 S5670 S5893-S5898 S5975-S5982 S5984 S5985 S5986.
- **The mend** (f0745c096): each row's miss line `else echo NO-<EXPECT>` reads `else echo "miss: no <expect in
  lower case>"`; S5981's `"NO-BRACKET-A body=$a unguarded=$u"` keeps its two counts. Nothing else in the rows moved
  (plant, witness, suites). Each file gets a dated MENDED comment line.
- **S5658** (its expect was the absence branch `OFF-NO-WV`, met by a compiler that prints nothing): the probe
  now asks for a PRESENT walk macro in the OFF artifact and no walk selector call, expect `OFF-WALK-MACRO-ONLY`.
  On the S5658 plant (a hand build of its two BEFORE/AFTER pairs) it prints the miss line
  (r64u3rb_evidence/s5658_reach_clean_vs_plant.log).
- S5667, S5890, S5891 and S5950 are main's mends, taken at the merge and left alone.
- **After:** `reach_shape.py --all`: 1144 probes, **0 refused**.
- **Fake compilers:** `reach_fake_all.sh` (CC=gcc-16, a clean build of the committed f0745c096) over every U3 row
  plus main's four walk rows, 38 probes (r64u3rb_evidence/reachfake/table.tsv):
  - **37 honest:** they pass on the clean compiler and fail under both `/usr/bin/true` and `/usr/bin/false`.
  - **0 vacuous**, 0 passing under one fake, 0 failing on the clean tree.
  - **S5983 "not reached by a fake":** its probe reads `tests/memfn/rows_check.py`'s text (GRANT_OPEN) and runs no
    compiler, so no fake can reach it. Its miss line (`NO-HOLD`) does not hold its expect (`HOLD-DECLARED`), so
    it can fail. This is not one of the 29.
- **Red on its plant:** the 29 mends change only the probe's miss text (and S5658's probe), never a plant or a
  witness, so each row's detection is the one cloud mechrows judged before (R-5, R-16). More than three rows go
  to ONE cloud mechrows run (BOILERPLATE), so the re-judging is the kit's cloud send at this tip. The one row whose
  probe changed in substance, S5658, was checked on its plant by hand (above).

## RECHECK-2 (r425, R-20 4)

- **U3's place lint** for the walk pair is tests/memfn/routing_shape.py leg (d): a function body that holds a walk
  macro `#define`/`#undef` is red. Its name class was `_MF[0-9]+_WV` only; walk_vector.md's rule covers every
  `_MF<digits>_W<letter>` name.
- **The fix** (b7673dea5): `WALKDEF` reads `_MF[0-9]+_W[A-Za-z]\b`. One unknown-letter control joins the
  CONTROLS: "an unknown-letter walk pair inside a body" (a `_WQ` pair), which must be red.
- `routing_shape.py --selftest`: 29 PASS (r64u3rb_evidence/recheck2/selftest_tip.log).
- With the old `_WV` regex put back, the new control FAILS, and it is the only one that does
  (selftest_reverted_regex.log; rc 1).
- I did not widen simd_floor_check.py's `WALK_NAME`. That name class ADMITS a pair, so widening it would let a
  `_WQ` pair through. Its exclusivity leg already reds any inserted line it does not admit, whatever its name.

## The pin package (R-20 5, found by grep)

- **(B) identity FILEPIN** (tests/codegen/run_recursion_identity.sh): self-pinned to the merge c6bcfe2f8, abi
  122 unchanged. No later lane commit touches src/, cli/, lib/ or memfn/src/. The manager re-pins to the landing
  merge. ABASEPIN stays main's 029d24b38.
- **abi 122 readers:** `PCREC_ARTIFACT_ABI` 122 at the tip, main 121. No main commit bumped the abi, so U3's
  readers (match_api.md, run_codegen_tests.sh, abi_changelog.md, S693) need no change. A grep for 121 finds no
  live reader.
- **tests/ci/cloud_mech_shards.tsv:** regenerated by its kinds.tsv command (`cloud_units_plan.py mech --measured
  tests/ci/measured_mech.tsv --setup 70 --slots 30 --waves 4 --write`). `tests/ci/cloud_population.sh`: mech 120
  shards hold the 2676 ids exactly once; axes, ubsan and asan hold.
- **docs/summary/testing.md:** drifted on tests/mech/run_sabotage_matrix.sh (U3's memfnrows arm). Its claim
  (one planted bug: run_sabotage_matrix.sh ID) is unchanged; `verified:` bumped to the merge, and drift is 0.
- **Readers of the old pins:** `git grep d4d81d3e0` finds only the FILEPIN chain's history.
- **Checks run:** `m6read_check_sab_anchors.py` green; `check_sab_reach_arms.py --selftest` green.
- **Pins moved by main's corpus:** the suites below re-read them (rxtsource, startset, rows/decider census).

## Suites that count, at the tip and at BASE

Run one suite after another on the Mac (gcc-16, PROCS=6, PCREC_BOXLOCK=0), at the tip in the worktree and at BASE in
the pristine a6502f523 export (r64u3rb_evidence/suites/: the summaries, plus each red suite's FAIL lines per side).
The tip column ran at d7fa432d7; later commits change only documents.

| suite | tip | BASE | red only at the tip |
|---|---|---|---|
| test-registry | green (133 s) | green | none |
| test-codegen | red: run_codegen_tests ([SABCOMPILE]: S-U11 pc4_check.c, S3602 no recipe), run_size_term (K100), run_case_spelling_identity, run_residual_twins (empty .text) | red: the same four scripts, plus 3 FAIL lines the tip lacks (reach_shape selftest, Sg1/Sb1 runner) | **none** |
| test-rxtsource | red: C3 verify_rxt (the Mac python 3.9 oracle), K255's refusal names `/var/tmp` | red: the same, plus C1 leg A/B/C disagreements | **none** |
| test-memfn-g2 | red: run_g2_win `floor default loops report: 5 < 7` and `head 64` (twice, traced too); 70,249,059 checks pass | red: the same 4 lines, identical | **none** (the Mac-only floor, kit journal 2026-12-12, pre-existing) |
| test-startset | green (39/0) | green | none |
| test-memfn-rows | green; rows_check prints q16 OPEN at CANDIDATE (R-2) | green | none |
| test-gentimeout | green | green | none |

BASE's extra reds come from running in an export with no `.git` (the reach selftest and the runner rows read the
repository). Every tip red is also red at BASE, so the merge brings no red of its own. The cloud test run at this tip
is the kit's to send (R-20).

**Answers, G2-WV at the tip** (`run_g2_win.sh --wv`, armv8-a native, gcc-16; r64u3rb_evidence/g2wv/g2wv.log): 363
cases compared (d>0 112), 52,827,390 cells and 485,820 entry cells, bitmap writer 363, **checks 1419 passed, 0
failed**. These are the r64u3 figures exactly. 277 cases are LISTED, not compared (no walk macro at OFF).

## R-21: the C4 allowlist rows (cloud test run 52954232624 at d7fa432d7)

- **The red:** the cloud's one red was test-memfn-arch. It found 19 vocabulary hits with no allowlist row, in
  S5975-S5982 and S5984-S5986 (their headers and SAB_REACH name the walk level, `-fmemfn-simd=armv8-a`, intrinsics
  and headers). These rows came from lane r64u3fix (f3584b24e); I did not run test-memfn-arch in this lane before
  the hand-back, which is how it was missed.
- **The fix:** 19 rows appended to tests/memfn/c4_allowlist.tsv, one per (file, class), each count exactly the
  measured hits, with the S5650-S5898 reason form. No class or count was widened.
- **The check:** `make CC=gcc-16 test-memfn-arch`: 32 passed, 0 failed. `tests/memfn/run_arch_blind.sh`: 32 passed,
  0 failed.

## For the kit: the cloud mechrows list

These are the 30 rows this branch mended or added since U3's last cloud mechrows run: the 28 mended wv rows, S5658,
and S5975-S5986. Eleven of S5975-S5986 are among the 28, so the union is the 28, S5658 and S5983, which is 30, the run's maximum.

    --rows S5650,S5651,S5653,S5654,S5655,S5658,S5659,S5661,S5666,S5668,S5669,S5670,S5893,S5894,S5895,S5896,S5897,S5898,S5975,S5976,S5977,S5978,S5979,S5980,S5981,S5982,S5983,S5984,S5985,S5986

**Why S5983's probe is honest though no fake reaches it.**
- **What it reads:** the probe never runs `$PCREC`. It greps the text of tests/memfn/rows_check.py, found by path
  as `$(dirname "$PCREC")/../tests/memfn/rows_check.py`, for the literal GRANT_OPEN line that holds walk-vector-q16
  at CANDIDATE.
- **What the row plants:** S5983's plant is in that same file, `SAB_FILE='tests/memfn/rows_check.py'`.
- **Why a fake cannot make it pass:** a fake compiler replaces only `build/pcrec*`, so it can neither print nor
  remove that line. In a fake tree the probe reads the same rows_check.py text, which is why reach_fake_all calls
  it "not reached": no fake ran.
- **Why it can still fail:** its two outputs are `HOLD-DECLARED` (the expect) and `NO-HOLD`, and `NO-HOLD` does not
  contain the expect. When the GRANT_OPEN line is missing or changed, the probe prints `NO-HOLD` and fails;
  reach_shape agrees.

## For main

- walk-vector-q16 stays a declared CANDIDATE (R-2, R-10): the owner's YES (D147 addendum 8.4) is recorded. The
  timing that would lift it waits for the re-based U3 timing rule's freeze (R-9).

## STATE AT HANDOFF

OWED: none

- Charter: R-20, steps 1-5 done; then R-21. Last ruling applied: R-21.
- No queued jobs, no borrowed trees (hand exports only, under the lane scratch). The Mac lock was released at
  hand-back.
- Cloud runs (test, recidentity, mechrows for U3's rows at this tip) are the kit's to send (R-20).
