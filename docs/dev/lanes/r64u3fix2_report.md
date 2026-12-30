# r64u3fix2 — R-12: the target check's cell cut by a callee fixpoint; S5981's REACH

Lane r64u3fix2 (opus), 2026-12-30, branch `lane/memfn-r64u3` (from a45099977). The brief: apply the kit manager's R-12 (R-17: not applied at a45099977) and check S5981's SAB_REACH on the clean and the planted compiler.

## Summary

- **R-12 is applied.** In `memfn/tests/check_targets.sh`, `cut_cell` no longer drops selectors by a name list (`g2v_[fc]N`, `_mfN_vsN`).
  - A stamped helper is judged by its stamp alone, as before.
  - Every other block is kept iff every function defined in the same text that its body names is kept. This is computed as a fixpoint, so a dropped callee drops its callers.
  - U3's walk selector `g2vu1_mf1_wv` is now dropped from the x86 w16 cell, because its callee `__w32` is dropped.
- **An in-script control, `cut_control`, runs on every host.** It is plain awk over a synthetic text, so the arm64 Mac runs it too.
  - The text has a selector under a new name (`ctlq_pick7`) over a wider stamped helper, and a wrapper written before that selector.
  - The control is RED when the cut is reverted to the name list, and RED on a one-pass cut. It is green at the fix.
- **The x86 cells, run by hand on this Mac, are GREEN at the fix:**
  - w16 at `-march=x86-64 -mno-sse -msse2`, 70 functions kept;
  - w32 at `-mavx2`, 147 functions kept.
- **Under the old cut the w16 cell is RED** with the cloud's error, which clang words as `call to undeclared function 'g2vu1_mf1_wv__w32'`.
- **S5981's REACH printed BRACKET-A on both binaries, so it was fixed.**
  - A bracket is the sink's RECORD, not emitted bytes. The plant's artifact is byte-identical except for `RX_SIMD_GUARDED_BYTES`.
  - The probe now reads that stamp. Measured against the q16 deny, the unguarded bytes the walk level adds must be fewer than bracket A's own 211 bytes.
  - Result: clean prints BRACKET-A (9 unguarded bytes); the plant prints `NO-BRACKET-A body=211 unguarded=223`.

## R-12 fix

- **Defect class (K35):** the check enumerated the generators' selector names by hand, and U3 added a selector (`<H>wv`) that the list did not name.
  - Only one site cuts cells: `cut_cell`. The triage's grep found no other cutter, and `span_forms/cards.py`'s V-selector regexes are not cell cutters.
  - The historical drill `docs/design/memfn/neon_v/n0_drill.sh` copies the old rule. It is design evidence that is never run by make, so it is left as it is.
- **The change:**
  - In `memfn/tests/check_targets.sh`, `cut_cell`'s awk collects the blocks first. It strips string literals and comments, then reads each block's identifiers that name a function defined in the text, and runs the fixpoint over the unstamped blocks.
  - The header (rule 5) is rewritten.
  - `memfn/tests/NOTES.md` is updated.
  - `docs/design/memfn/neon_v.md` §8.4 rule 5 carries a SUPERSEDED note on its drop rule.
- **Stamped helpers stay judged by stamp only, on purpose.** If a w16 helper called a w32 helper, that would be a kit defect. The compile must still red it, and the fixpoint must not hide it.
- **The widest cell now keeps more.** It keeps and instantiates the 49 selectors (`g2v_f*`, `g2v_c*`, `g2vu1_mf1_vs0`) that the name list dropped at every level, and it compiles green. This is more coverage, not less.
- **Evidence** in `docs/dev/lanes/r64u3fix2_evidence/`:
  - `x86cells.sh` is the hand procedure. It renders natively at top `x86-64-v3`, uses the check's own `cut_cell`, and compiles with `clang -target x86_64-apple-macos`.
  - `x86cells_fix.txt` (GREEN) and `x86cells_old.txt` (RED w16) are its two runs.
  - `control_runs.txt` holds the fixpoint run (green) and the one-pass run (red). `control_revert.txt` holds the name-list run (red).
  - `check_targets_arm64.txt` is the whole check at arm64, `TARGETS_GCC=gcc-16`: rc 0, `needs suffice at 1 levels`.
  - `check_targets_arm64_revert.txt` is the whole check with only `cut_cell` reverted: rc 1, the cut-control MISMATCH.
- **S3004's clean-tree arm:** the row's arm is memfntargets (`tests/memfn/run_targets.sh`). Its numbers are under "Checks run". The anomaly itself was x86-only, and the x86 cells above are the leg that was red.

## S5981 REACH

- **Before:** the probe grepped for the bracket-A function. The plant leaves that text in place, so the probe printed BRACKET-A on both binaries (`s5981_reach_old.txt`).
- **Why the probe could not tell them apart:** the diff between the clean and planted artifacts at armv8-a and at x86-64-v3 is only the stamp. Clean is `0x8d5`, the plant `0x801` at armv8-a; at x86-64-v3 the plant is `0x10f3`. That is 212 bytes, which is bracket A's 211 bytes plus its newline.
- **After:** the probe renders `\d{8}` twice at armv8-a, once by default and once with `--memfn=no-walk-vector-q16`.
  - It computes U = (bytes added) − (guarded bytes added).
  - It prints BRACKET-A iff U is smaller than bracket A's own block size.
  - Both binaries were run through `bash -c "$SAB_REACH"` in a fresh cwd (`s5981_reach_new.txt`):
    - clean: BRACKET-A;
    - plant: `NO-BRACKET-A body=211 unguarded=223`.
- **How the plant compiler was built:** in scratch, `window_find.c` was planted from the row's own SAB_BEFORE/SAB_AFTER, its object replaced in a copy of `libpcrec.a`, and `cli/main.c` relinked.
- **SAB_REACH_EXPECT stays `BRACKET-A`.** The row's verdict path is unchanged.

## Checks run

- `make -s test-plan-lint`: rc 0 (checks passed 2, failed 0).
- `python3 scripts/m6read_check_sab_anchors.py`: all runner plants apply.
- The `memfn/tests/check_targets.sh` whole check at arm64: rc 0. With the cut reverted: rc 1 (above).
- `make CC=gcc-16` under the lock (14:47): rc 0 (nothing to rebuild).
- `make strict CC=gcc-16` under the lock: rc 0. It printed "whole tree compiles clean with -Werror -Wshadow; the kit's target table check passes" (`strict_tail.txt`).
- memfntargets, the arm S3004 uses (`tests/memfn/run_targets.sh`, `LIBPCREC=build/libpcrec.a CC=gcc-16`, the clean tree): rc 0, checks passed 4, failed 0 (`run_targets_arm64.log`). The clean-tree arm is green on this arm64 Mac, as it was before. Its x86 leg is the hand cells above.
- **A slip to own:** the first `make CC=gcc-16` ran outside the lock. My noclobber lock write failed, because r68rev3 took the lock within the same second, and the chain went on anyway. That make was a no-op: the build was current, its log is empty and the binary was unchanged. Every later heavy run took the lock.

## OWED

- None for this lane.
- The judge of the x86 leg on a real x86 host is the cloud: the next cloud `make test` or `mechrows` at this tip, S3004's memfntargets arm. The Mac cannot run that leg itself. The hand cells under `clang -target x86_64-apple-macos` are this lane's proof.

## STATE AT HANDOFF

OWED: none

Last ruling applied: R-17 (R-12 applied). Tip: see the handback. No queued jobs; no borrowed trees; the Mac lock released at 14:47:51.
