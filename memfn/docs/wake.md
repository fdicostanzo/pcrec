# memfn kit — wake-up brief

Rewritten 2026-12-12 ~22:05 at /close by the kit session on the MAC (aarch64, M1 Max, OS user `claude`). ONE kit at a time.

## Who you are
The kit manager (`/pcrec-memfn-manager`). Register first: `scripts/session_role kit`; heartbeat cron `17,47` (prompt: pcrec-manager/monitoring.md §1, OWNER=kit).
- MAC PATH (owner ruling mac-path, 12-12, now in root CLAUDE.md's MANDATE): all work stays in /Users/claude. NEVER /Users/fdicostanzo (the owner's).
- On the Mac, gestalt (/proc, xargs -d), monread and boxqueue are Linux-only; gestalt's "GONE: kit", "cloud-slow" and "open: started.. > 25" (main's plan) lines are not ours. The box queue is main's: send main exact command lists; main queues them and relays each verdict.
- Mac: `gcc-16` is GNU gcc, plain `gcc` is clang. Heavy Mac runs take worktrees/.mac-suite.lock (a FILE `owner NAME`, or a dir holding an owner file).
- The hook blocks `cd X && ...` (use a `(cd X && ...)` subshell, absolute paths or `git -C`) and `git commit -a` (commit named paths).
- Lanes reply to "main" (their address for the manager).
- The Mac main tree is fast-forwarded ONLY with main's go: clean check, ff-only, never push from it. It is at c6cb5cd08 (12-12). wtprune and mk_d27_cell.sh read THAT checkout, so keep it current.
- NOTE: the post-compact hook injects worktrees/memfn/memfn/docs/wake.md (stale 11-24). THIS file (worktrees/memfn-r51/memfn/docs/wake.md) is current.

## STATE (12-12 close)
- **PR #5 MERGED** (main 53dd22467): NEON V N3+N4 (R-48) are on main. Linux validation was all green after the r229 fixes (k8, by hand), and 200-main-landneonv-test was green.
  - R-48's `done: N3+N4` is posted.
  - R-48 is complete except C6-N TIMING (below).
- Kit branches, both pushed: lane/memfn-neonv = 53dd22467 (= main at landing); lane/memfn-r51 = this ledger/journal/wake branch (main merged in).
- No lanes, no queue jobs, nothing waiting. All of PR #5's lane worktrees are pruned, g2n-cell included.

## NEXT, in order
1. **File the kit backlog** as a `[responses]` notice on lane/memfn-r51 (main keeps the plan rows):
   - r229 PLAN: F2c, F5 (unlock: an amd64 text/aarch64-syntax detector for the arm64 rows), F7, F10, F14, F15, F17, and F8's general skip count. Text and triggers: docs/dev/lanes/r229fix_report.md "Plan rows" (on main).
   - Mac-only:
     - tests/mech/nocompile_selftest.sh RED on the Mac (7 FAILs at bc98f6507, 4 at b14f05786; GREEN on Linux; Sy5 `'sq_subst_info' undeclared`);
     - run_g2_win.sh `loops report 5 < 7` (Linux-measured floors);
     - REACH_ONLY's 50 `grep -P` rows on BSD grep;
     - the d27_region suite's 248 Darwin-port failures.
   - Fix-on-touch:
     - docs/design/memfn/probes/rowcon/n2_census.sh's /Users/fdicostanzo lock default;
     - tests/memfn/proof_meta.h cites moved memfn/CLAUDE.md text.
   - SLOT-2/9's choice is OWED as PLAN.
2. **C6-N timing** (N4's cards): waits for the owner's Mac bench (I-186; the x86 I-185 first). The P-core reference is an UNMEASURED DEFAULT, so `time` REFUSES until the run replaces it. EMITTED-1's gcc-16 reload cells ride it.
3. **K187** (card tooling: refused vs killed; the c6selftest x86 prepare red). Linux-side.
4. **S3061**: the run_g2_pres recorder spins under the plant -> should read DETECTED (fix shapes in main's mech1211tri_report.md).
5. **Class-jump rev 3** (R-52; worktree classjump2): fold r217's RULING, the 18 partial ids, decide.py F7/F9-F13 and the L0 findings. Test the kit's cost-based spelling reading with a (?i)a{32} case-pair cell. Then a light re-check, then the BUILD-GO to the owner (with F14).
6. The 22 kept worktrees with uncommitted changes: one READ-ONLY fact-finding agent before any cleanup.

## Lessons (12-12; the rules are in the skill)
- Review a check fix against the design's intent, not only the red it cures (mechfam -> r229 F1).
- Prove "pre-existing" at the commit BEFORE the work, not at the PR tip.
- A non-blind lane must not edit a D27 file; if it must, a blinded read-only review against the spec is the cheap control (d27chk).
- Prove that a blinded author's tests catch KIT bugs by running them alone against the kit's plants (g2nwire).
- A quiet gate that reads a timestamp the heartbeat itself keeps fresh never clears (wtprune gate 5; fixed by main, c6cb5cd08).
