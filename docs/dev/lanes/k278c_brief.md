LANE k278c (sonnet): r422's four small fixes, then the last cloud runs
Read docs/dev/lanes/BOILERPLATE.md FIRST and follow it.
Scope: only worktrees/k278b (branch lane/k278b, yours now; tip 283863893) and /var/tmp/pcrec-pcrec/scratch/k278c/. No `rm` on a variable or glob.

TASK (TIER sonnet): review /home/pcrec/projects/pcrec/docs/dev/reviews/2026-12-30-r422-k278b-code.md (on main; the critic's diffs beside it
in r422_k278b/). First merge main (`git merge main`, alone in its command; it holds the review and a time-limit fix in run_size_term.sh).
1. F1: apply r422_k278b/fix_err.diff (read it first; the comment above `compile_fitted` says "the FIRST refusal is the answer": make it
   say what holds now). limits.md 8.4 para 5 and tuning.md 5.5 para 2: "the first run's" becomes true again, one sentence each, no history
   in the spec. Pattern H as a cell where refusal texts are tested (tune_refusals.py or run_fallback_table.sh): the text names the factor,
   and that factor compiles.
2. F3: one `shape` row on K278's pattern in run_fallback_table.sh (c); show that the planted pa.diff reds it.
3. F4: a floor of 1 on [sel]'s "dropped theirs for size" count in run_prefilter_collapse.sh; show that pb.diff reds it.
4. Movers: k278_evidence/movers.py against the tip before your change. Expected: no compiled artifact moves; only refusal texts move. List
   every moved text; each must name an option that then compiles (run it) or no option.
K282 (F2) is NOT yours.
RULINGS ALREADY MADE: the table at the head of the review. RULINGS FILE: worktrees/k278b/docs/dev/lanes/k278c_rulings.md
IDS YOU MAY USE: S5967 (a planted mistake that puts the first run's text back; mech row and shard table with it).
ARCHITECTURE NOTE: none: not a feature. BUILD GO: bug fix, D203; review r422's dispositions.
STOP RULE: a moved artifact, or a fix that needs more than the review says: stop and report.
PREMISE TEST: pattern H refuses today without naming --unroll, and `--unroll=1` compiles it.
CHECKS HERE: make strict, test-core, test-rungselect, test-registry, test-doc-lint, test-spec-history, the scripts you touch, and
run_vm_identity.sh; run independent ones at the same time. BOX: at most 6 niced processes. FILEPIN/ABASEPIN: re-pin if the identity gate asks.
LAST ACT: scripts/cloudrun with --owner main and the explicit sha: test, recidentity, axes, and mechrows (S252 S420 S5320 S5322 S5323 S5960
to S5967), name k278c. Prove them with `git ls-remote origin 'refs/heads/cloud/*/*/k278c*'`. Do not wait for them.
DELIVER: k278c_report.md, at most 40 lines, `scripts/lanecheck k278c` passes, committed.
