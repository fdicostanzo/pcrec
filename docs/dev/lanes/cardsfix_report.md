# cardsfix report: cards.py c6selftest pool-refusal defect

## Summary
Base 6882e448a. Premise held: at the base, a full Mac `c6selftest` died at the x86 prepare (`reach build c6_hex32 on:` clang x86
intrinsics include errors, a RuntimeError traceback, rc 1; after a plain `make CC=gcc-16`, which the lane's fresh worktree needed
first). Fixed: (b) the diagnostic gap, the Mac host guard, and a planted control. NOT established: (a) the Linux refusal's cause
(see next section). Mac now: `c6selftest` 185 rows, 0 failed, 2 SKIPPED groups, rc 0.

## Cause of the refusal
NOT ESTABLISHED; it needs a Linux run, because every input of the refusal is a BUILT x86 layout (nm + objdump of exes the Mac
cannot build), and no Linux log of the refusal survives (the selftest's `run_time` captured the `FAIL POOL REFUSED ...` lines in
its own buffer and printed only the exit code, so even the red run never showed them: that capture IS defect (b)).
Evidence gathered on the Mac, host-independent:
- The plan is sound: for C6 c6_hex32 every C6_DISJOINT pair has both pools present (no "a pool was not proved"), and the
  (prelude mod 64, alignment flags) sets of every pair are DISJOINT for layers on, off, off-clang, on-a64 over three text keys
  (probe in scratch, not committed). So the refusal is not from arm_pool's draw or from a missing pool.
- It is therefore from the BUILT descriptors: a per-pool `pool_refusal` clause (the r44 C 32-B clause, the 64-B/relative clauses,
  or the "fewer than POOL_SIZE distinct layouts" clause) or `pool_disjoint_refusal` sharing a built layout between a pair.
  Most likely: the design premise (stated at the LAYOUT-DISJOINT POOLS comment) that the built descriptor depends only on
  (prelude mod 64, alignment) fails on the Linux compiler for the re-time pools (e.g. function alignment snapping), the shape that
  already fired "11 of 54 pools" once. This is a hypothesis, not a finding; the Linux commands below name the pool and rule.
- Not the exe cache or the plant state: build_cell names exes by content (text, prelude, flags, compiler), and run_time clears PLANT.

## Diagnostic fix
- `pool_refused_text` is the one wording: `POOL REFUSED <pat> <arm> <layer> <first pass|re-time round N>: <why> [rule: <fn>]`;
  pool_proof (incl. the "no search symbol" case, which named no rule before) and `dry` use it; the disjointness refusal ends
  `[rule: C6_DISJOINT pairs, ruling (c)]`.
- `pool_refusal_exit_text`: the prepare's exit message now carries the count and every refusal line (stderr), not "a pool was
  refused"; the C6 text-check exit names its count and first failure.
- The selftest's PREPARE row appends the refusal lines to its own text when red; the pool-overlap plant row now also demands the
  pool (H64.b) and the rule in the message.
- Planted control (host-independent, runs on the Mac): a pool of one layout through the real pool_refusal and exit text must read
  RED, exit 2, naming pattern, arm, layer, round and rule; a clean pool refuses nothing. Mutant check: dropping the pattern/arm
  from `pool_refused_text` turns the row red (1 FAIL), restored by `git checkout`.

## Host guard
`X86_HOST` (uname machine x86/AMD64). Off x86, c6selftest prints `SKIP  c6selftest: ...` for two groups (the x86 timer end to end:
PREPARE plants, PREPARE, layout-disjoint proof, DRY rows, rule_710 move, no-manifest refusals; and check_c6's controls and 6
plants) and its last line counts them: `185 rows, 0 failed, 2 SKIPPED (<names>)`. The no-manifest rows are skipped too, since
without a manifest they would pass for the wrong reason. The skipped block is reindented, not edited: unexecuted on the Mac.

## Checks run
Mac, gcc-16, under worktrees/.mac-suite.lock: base c6selftest (red, above); c6selftest full after the fix: rc 0, 185/0/2 skipped;
`make strict CC=gcc-16`: rc 0; `cards.py selftest`: 222 checks, 0 failed, rc 0 (about 25 min on the Mac). Parpool question: `c6selftest` is NOT under parpool.
It takes ~1 s on the Mac (x86 rows skipped); on Linux it builds ~20 compiles serially (its x86 rows share globals PLANT,
COMPILE_OK and sub-rundirs, so units are not independent): not small, not built; worth sizing only if the Linux time is minutes.

## Linux command list for main
From a worktree at this branch, after `make -j16`, `TMPDIR` under the temp root:
1. `timeout 3000 python3 -I memfn/tests/span_forms/cards.py c6selftest $PCREC_TMPDIR/scratch/cardsfix/c6lin > c6lin.log 2>&1; echo rc=$?`
   expect 0 FAIL if the cause is environmental-benign; if red, the PREPARE row now ends with the refused pools, rounds and rules.
2. `grep -E "POOL REFUSED|pool refusal" c6lin.log`
3. Direct: `timeout 1800 python3 -I memfn/tests/span_forms/cards.py time $PCREC_TMPDIR/scratch/cardsfix/prep --prepare --cards C6 --patterns c6_hex32; echo rc=$?`
   the stderr names every refused pool (`[rule: pool_refusal]` = a per-pool clause; `[rule: C6_DISJOINT ...]` = a shared built layout).
4. Send that output to the kit: the cause fix needs it (likely an arm_pool shift or layout descriptor change).

## Class and siblings
Class: a refusal whose detail goes to stdout while the exit message and any capturing caller see only a generic line ("populations
nobody counts", learnings 3). Siblings by `grep -n 'print("FAIL"' memfn/tests/span_forms/cards.py`: 5 sites (2286 C6 text check,
fixed; 2320 pools, fixed; 3632, 3675, 3711: dry/c3 deny checks, their `SystemExit` messages generic "failed; no timing", unfixed,
not captured by a selftest). Class-level shape: one `refusal_exit(lines)` for all of them (not done: scope).

## Charter-vs-committed checklist
(b) diagnostic: done. Host guard with counted SKIP: done. Planted control: done. Mac c6selftest 0 FAIL: done. (a) cause: NOT
established, Linux list given. Parpool: reported. No edits outside memfn/tests/span_forms, docs/dev/lanes.

## STATE AT HANDOFF
Rulings file last entry applied: none (empty at every re-read). Branch lane/cardsfix, Mac. cards.py selftest 222/0 rc 0; c6selftest 185/0/2 SKIP rc 0; strict rc 0. Nothing owed except the Linux command list. Mac suite lock released.

OWED: none
