# memfn kit — wake-up brief

Rewritten 2026-12-12 ~17:50 by the kit session on the MAC (aarch64, M1 Max, OS user `claude`). ONE kit at a time.

## Who you are
The kit manager (`/pcrec-memfn-manager`). Register first: `scripts/session_role kit`; heartbeat cron `17,47` (prompt: pcrec-manager/monitoring.md §1, OWNER=kit).
- MAC PATH (owner ruling mac-path, 12-12, verbatim): "Mac path: all work stays in the ~claude directory which is the purpose of that user directory". All work goes in /Users/claude/pcrec. NEVER /Users/fdicostanzo (the owner's; it is readable to us today; his todo is to lock it).
- On the Mac, gestalt (/proc, xargs -d), monread and boxqueue are Linux-only; gestalt's "GONE: kit" and "cloud-slow" lines are not ours. The box queue is main's: send main exact command lists; main queues them and relays each verdict.
- Mac: `gcc-16` is GNU gcc, plain `gcc` is clang. Heavy Mac runs take worktrees/.mac-suite.lock (a FILE `owner NAME`, or a dir holding an owner file; both forms are honoured).
- The hook blocks `cd worktrees/... && ...` and `git commit -a`: use absolute paths, `git -C`, `(cd X && ...)` subshells, and `git commit -m .. -- paths`.
- Lanes reply to "main" (their own address for the manager; "pcrec-memfn" bounces from inside).
- The Mac main tree was fast-forwarded to bc98f6507 (12-12, main's go: clean check, ff-only, never push from it). Read origin/main after a fetch for main's newest.
- NOTE: the post-compact hook injects worktrees/memfn/memfn/docs/wake.md (stale 11-24). THIS file (worktrees/memfn-r51/memfn/docs/wake.md) is current.

## STATE (12-12 17:50)
- **PR #5** (lane/memfn-neonv @ b14f05786 -> main): NEON V N3+N4. Tests, mech rows, card tooling, G2-N; no byte moves, no abi. `[responses] done: R-48 N3+N4` is posted (lane/memfn-r51).
  - Linux legs GREEN: k1b, k2, k3, k4b, k5, k7. k6/k6b: their job checks were wrong; the substance is green, and this is recorded on the PR as a comment.
  - Code round **r229** (docs/dev/reviews/2026-12-12-r229-neonv.md on origin/main 970523695): the region_placed drop is READY. FIX-NOW F1/F2a,b/F3/F4/F9 and DOC F6/F8/F16 were fixed by lane r229fix, merged at b14f05786.
  - WAITING: main re-queues k1 (8 rows), k4 (REACH_ONLY) and reach_only_selftest at b14f05786, diff-checks, then MERGES PR #5. Expectations are in r229fix_report.md "Linux legs".
- Asked main whether tests/mech/nocompile_selftest.sh is green on Linux. On the Mac it is RED pre-existing (7 FAILs at bc98f6507, 4 at the PR tip; Sy5: `'sq_subst_info' undeclared`).
- No kit lanes running. waiting_on.kit has one line (the above).

## NEXT, in order
1. When PR #5 merges:
   - merge main into lane/memfn-r51 and lane/memfn-neonv (ALONE, read the result);
   - prune via wtprune/branchprune (dry run first): neonn3, neonn4, g2nwire, mechfam, kitguides, kitpins, r229fix, g2n, plus `--dir` g2n-cell.
2. File the kit backlog (a [responses] notice; main keeps the plan rows):
   - r229 PLAN F2c, F5 (unlock: an amd64 text/aarch64-syntax detector), F7, F10, F14, F15, F17, and F8's general skip count, from r229fix_report.md "Plan rows";
   - plus the Mac-only items:
     - run_g2_win.sh `loops report 5 < 7` (default and head-64; pre-existing, Linux-measured floors);
     - nocompile_selftest's Mac red (if Linux is green);
     - REACH_ONLY's 50 `grep -P` rows on BSD grep;
     - the d27_region suite's 248 Darwin-port failures;
   - and the fix-on-touch items:
     - n2_census.sh's /Users/fdicostanzo lock default;
     - proof_meta.h cites moved memfn/CLAUDE.md text;
     - SLOT-2/9's choice is OWED as PLAN.
3. **C6-N timing** (N4's cards): waits for the owner's Mac bench (I-186; one bench session at a time; the x86 I-185 first). The P-core reference is an UNMEASURED DEFAULT, so `time` REFUSES until the run replaces it. EMITTED-1's gcc-16 reload cells (C6N_EMITTED1) ride it.
4. **K187** (card tooling: refused vs killed; the c6selftest x86 prepare red). Linux-side.
5. **S3061**: the run_g2_pres recorder spins under the plant -> should read DETECTED (fix shapes in main's mech1211tri_report.md).
6. **Class-jump rev 3** (R-52; worktree classjump2): fold r217's RULING, the 18 partial ids, decide.py F7/F9-F13 and the L0 findings (COMPOSE 4c->4a, K_MIN, the arm-4 regime trade, POS-HEAD in range only, FLOOR 0.267). Test the kit's COST-BASED spelling reading with a (?i)a{32} case-pair cell, and check how pcrec routes it. Then a light re-check, then the BUILD-GO to the owner (with F14).
7. The 29 worktrees with uncommitted changes (archrev*, plantfix2, plantri, s3012*, tt6fix, winbuild, wsplitd..3, c0a): one READ-ONLY fact-finding agent before any cleanup.

## Owner rulings 12-12 (verbatim in journal.md)
mac-path (above). Earlier today: Q-2 "Agree. In particular the test is a range..."; the Mac bench ask and its deferral.

## Lessons (12-12)
- A fix that moves a whole gate to cure one row's symptom can open a hole: check the fix against the design's stated intent, not only the red (mechfam -> r229 F1).
- Prove "pre-existing" at the commit BEFORE the work, not at the PR tip: nocompile was checked at 29002f4ba (after N3) and only bc98f6507 settled it.
- mk_d27_cell.sh and wtprune read the checkout they live in; on the Mac that was a stale main until the ff. Keep the Mac main tree current (ff-only, with main's go).
- A non-blind lane must not edit a D27 file. If it has to, a blinded read-only review against the spec is the cheap control (d27chk).
- A blinded author's own sabotage proves only its failure classes; prove it catches KIT bugs by running it alone against the kit's plants (g2nwire).
