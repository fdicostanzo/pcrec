# memfn kit — wake-up brief

Rewritten 2026-12-30 ~11:55 by the kit session (Mac, /Users/claude/pcrec). Trust this over the post-compact hook's injected wake: the hook reads worktrees/memfn, an 11-24 copy.

## Who you are
The kit manager (`/pcrec-memfn-manager`).
- **Ledger branch:** lane/memfn-r64 (worktrees/memfn-r64): journal, responses, wake and filed reviews. Push after each commit.
- **Main:** pcrec-main at `bridge:session_01EedbhbAh33FcqxLKuEZtEg`. Reply to every message in one line.
- **Heartbeat:** cron 46178422 (`17,47`). The waits list is worktrees/.mgr/waiting_on.kit.
- **On the Mac:** strict uses CC=gcc-16; the suite lock is the FILE worktrees/.mac-suite.lock. Use `(cd X && ...)` or `git -C`, never `cd X && ...`; never pkill -f. Run `make -s test-plan-lint` before every ledger commit (PL14). A lane's NAME_rulings.md is gitignored by design: rulings live there, in the filed review's RULINGS section and in the journal.
- **Owner rule D252 (sharpened):** the kit's macros may say `#if clang`, but NO kit TABLE (row, condition, cost, limit) names a compiler or carries per-compiler values. The output is the same text for every compiler.

## ORDER (main's): R-67, then R-68, then U3 lands. Fixed-place groups wait for R-67 and R-68.

## R-67: the gcc one-loop (D249)
- Branch lane/memfn-r67, worktree r67design.
- Design walk_loop.md: r425 said REVISE, and rev 2 by lane r67rev2 (opus) is due ~14:30. It runs the full 605-row clang census. Rulings R-1..R-5, R-D252 and R-D252b are in r67design_rulings.md.
- Table walks keep today's text (LOOP-7). The done-when is loopwhy part 2 on main's FROZEN list: origin lane/r67list c36d60faf, fresh3.tsv (190 rows, sha256 55bfaab9..) and r67time_rule.md (sha256 f6b062c1..), with 4 placements and 16 rounds fixed by the rule. The kit WRITES the night job, in U1, with a 2-row smoke.
- Ids S5990-S5999 (S5999 is the D252 check). Reviews: r426 for the code.
- Then: a one-critic re-check, the U1 build and job, r426, and by 23:00 for tonight's window (after 01:00), else the next night. Tell main by 18:00 which night it is.

## R-68: the two limits (D251)
- Branch lane/memfn-r68, worktree r68design.
- Design hop_limits.md plus the DRAFT rule r68time_rule.md: r428 said REVISE. Rev 2 by lane r68rev2 (opus) is due ~17:00.
  - ESH-2: measure the advance on FAILING probes.
  - ESH-1: hex8 keeps the jump under every analysis.
  - The floor is the owner's ONE-ROW shape (R-D252c): both tests plus the count in the text, the macro picks. Taken unless the numbers show it worse.
- Ids S6001-S6009. Reviews: r429 for the code. Earliest night 12-31/01-01.

## U3: the vector walk rows
- Branch lane/memfn-r64u3, worktree r64u3, lane r64u3fix (opus): the r424 fixes.
- Rulings R-1..R-14 are in r64u3_rulings.md. Key ones:
  - R-12: fix check_targets.sh's cut_cell with a callee fixpoint; it made the S3004 cloud anomaly.
  - R-13/14: the local mech batch was STOPPED by the manager at ~11:50 and the lock released. S5982-S5986 get hand checks.
- The lane has been unresponsive since ~10:50 (last commit f3584b24e at ~09:15). If it stays silent, take over from its committed state and its uncommitted diff.
- Its rule stays DRAFT; nothing is timed until R-67 is in. The Mac q16 verdict is YES (D147 add. 8.4, gcc-16 judges) and also waits for R-67.
- Ids S5975-S5986. r424 is filed (77dd4d907).

## OWED
- Prune: r64u2p, r64rev4, r64u2, the r424/r425/r428 round dirs (~12 GB in scratch/crit-memfn-walkvec-code).
- S5660 is a later kit unit (wf_ren_check's below-row plant).
- The `\b(\w\w)\b` hop is its own owner item; NO work until main relays it.

## Lessons (12-30)
- A long local mech batch on the Mac starves every other lane's lock: mech is judged in the cloud.
- A timing job ships with an end-to-end 2-row smoke (r424 MEASURE-1).
- Check design premises statically before a stratum is judged (LOOP-7, LOOP-10).

## STATE UPDATE 2026-12-30 ~13:05 (supersedes the sections above where they differ)
- **R-67:**
  - rev 2 ANSWERED r425 (re-check filed 64261a7e2).
  - Lane r67u1 BUILDS U1 against rulings R-1..R-11 in r67design_rulings.md. Two hand-backs (R-7): (1) code, checks, census, the job (300-kit-r67time) with its smoke, and S5999, by ~18:00; (2) S5990-S5998.
  - Bit-test candidacy = cmps >= 3 AND (members span <= 63 OR non-members span <= 63) (R-9), with pinned mixed-set tests (R-11).
  - MAIN'S 4 CONDITIONS for timing tonight (R-8):
    1. the job records the commit plus a hashed manifest of the timed texts;
    2. it starts only with no open r426 finding that changes timed text or matches, and the cloud test green, by 23:00, else the next night (the kit gates this);
    3. not-before 01:00, with equal-matches checked inside the run;
    4. landing only with every row and the D252 check.
  - TELL MAIN AT 18:00 which night.
- **R-68:**
  - The r428 re-check says REVISE to rev 3 (filed 3dd8010e4 and 033488e1e).
  - (a) = the hop declined at k <= 2 (main agreed), with E_fail reported only.
  - (a) goes ALONE and first. Its likely night is 12-31/01-01. Lane r68rev3 (~16:30), then a re-check, the build and r429.
  - (b), the one-row floor, follows later.
  - Main's conditions: the k <= 2 wins counted with their cost; mark D judged on the moved k <= 2 sites; k >= 3 sites are the null.
- **U3 (done to d3bcbdb13; R-12 fixed; cloud deferred to re-base):**
  - Rulings R-12..R-16. The manager STOPPED two of its local mech batches (R-14, R-15).
  - S5984-S5986 are cloud-judged. It must confirm R-12 (the check_targets fixpoint) and S5981's REACH, then hand back. Then send cloud test and mechrows on its tip.
- **Lock rule:** r67u1 has PRIORITY on worktrees/.mac-suite.lock. No long local mech batches on the Mac.
- **borrowtree refuses on Darwin** (/var is a symlink): file it for main.
