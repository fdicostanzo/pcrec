LANE k278d (opus): the allocation-failure test meets `says_add`'s declared fallback
Read docs/dev/lanes/BOILERPLATE.md FIRST and follow it.
Scope: only worktrees/k278b (branch lane/k278b, tip 4ef9af5a0, yours now) and /var/tmp/pcrec-pcrec/scratch/k278d/. No `rm` on a variable or glob.

TASK (TIER opus): cloud test/k278c shard 11 is red: test-resource [F6(b)], tests/core/alloc_check.c, "W10 pcrec_emit_facts of a compile that
runs twice: allocation 2491 of 16469 (src/core/compile.c:1278) failed alone and the entry answered whole". Main's reading, to be TESTED, not
trusted: the site is `says_add`, which prints its line at once where no memory is left (its comment); nothing is lost and the artifact is right;
main has the same function and passes only because W10 samples one allocation in about 80 and its count is 16124, not 16469.
1. Show it on main's code: fail exactly that allocation there (scratch build; the injector's own single-trial form if it has one). Same result:
   the reading holds. Otherwise stop and report.
2. Why does the branch make 345 allocations more in that compile, with no artifact moved? Name the cause; if it is work done for nothing, say so.
3. Mend the test in the general form: a DECLARED fallback for an allocation, as W10 already has one for file calls (code 10 and its table),
   that is accepted only when the line really was printed (check stderr) and the answer is whole; named by function, not by line number; its count
   printed. Every `says_add`-like site (grep: an allocation whose failure is answered by another way) is judged once and listed.
4. Its control: a planted `says_add` that drops the line silently is red (S5968, mech row and shard table with it). The witness must reach the
   site for sure, not by the sampling: a trial aimed at that function.
INPUTS: a ready build of the injector for both trees: /var/tmp/pcrec-pcrec/scratch/mgr/allocinj (go.sh; over 100 s each, run it in the background).
RULINGS ALREADY MADE: D203. RULINGS FILE: worktrees/k278b/docs/dev/lanes/k278d_rulings.md. IDS YOU MAY USE: S5968.
ARCHITECTURE NOTE: none: not a feature. BUILD GO: test-side only; no edit under src/ unless item 2 finds waste of a few lines (then stop and report).
STOP RULE: any product defect: report it, do not mend it.
PREMISE TEST: item 1. BOX: at most 5 niced processes.
CHECKS: tests/core/run_alloc_tests.sh and the F6(b) section green on the branch; strict; doc lints; S5968 detected.
LAST ACT: scripts/cloudrun --owner main, explicit sha, kinds test and mechrows (S5967 S5968), name k278d; prove by ls-remote; cancel nothing.
DELIVER: k278d_report.md, at most 40 lines, `scripts/lanecheck k278d` passes, committed, then end.
