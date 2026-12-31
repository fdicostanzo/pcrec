LANE capu4d6 (opus): main, with the false-refusal fix, merged into the fixed-place branch
Read docs/dev/lanes/BOILERPLATE.md FIRST and follow it.
Scope: only worktrees/capu4d4 (branch lane/capu4d4, tip 783d1ecf6 and this brief's commit, yours now) and /var/tmp/pcrec-pcrec/scratch/capu4d6/.
No `rm` on a variable or glob.

TASK (TIER opus): merge main (23adf6783 landed K278/K281, lane k278b) into the branch: `git merge main` alone, then resolve. Conflicts seen in a trial:
docs/dev/history/claude_md/docs__dev__lanes.md (keep both lines), tests/ci/cloud_mech_shards.tsv, tests/codegen/run_fallback_table.sh,
tests/codegen/run_recursion_identity.sh, tests/memfn/d3_census.tsv, d3_floor.tsv. A conflicting COUNT is measured again on the merge, never picked.
Then the part no conflict shows: both sides changed src/core/compile.c.
- Mine to prove: a split attempt that is refused (`decline-split`, limits.md 8.4 para 1e) and a row that waits for `dial_spent` (para 5a) in ONE
  compile. Is the split denied in the second round too? Is `row_waits` set by an attempt that was dropped? Which refusal is told? Read the loop,
  write the cases, run them; compare the default with -fno-vm-free-search over the corpus with lowered size limits (rounds.py of
  docs/dev/lanes/k278b_evidence/ is a model): the same patterns compile, and a dropped split ships the denied build's artifact, text for text.
- tests/codegen/fallback_forms.py compares each fallback row with its flag: `decline-split` is a new row; it is compared or listed with a reason.
- A test row for the meeting of the two, and a planted mistake it catches.
RULINGS ALREADY MADE: r421, r422, r423; D203; the 345 extra allocations of fit_row_waits stay. A source change is allowed only for a defect of this
meeting, in a few lines, by the general mechanism; larger: stop and report.
RULINGS FILE: worktrees/capu4d4/docs/dev/lanes/capu4d6_rulings.md. IDS YOU MAY USE: S5987, S5988, S5989.
ARCHITECTURE NOTE: none: a merge of two reviewed units. BUILD GO: the owner's go for U4d-iv. You do not land it (the owner: byte-loop-gcc).
STOP RULE: a wrong answer: stop and report the smallest pattern.
PREMISE TEST: `git merge-base --is-ancestor 23adf6783 main`; the trial merge shows the conflicts above.
BOX: free until 20:00, at most 10 niced processes; run independent suites at the same time; no timing.
CHECKS HERE: strict, test-codegen, test-registry, test-doc-lint, test-spec-history, test-plan-lint, run_split.sh, test-resource, the D3 floors,
test-ci-shards, cloud_population.sh.
LAST ACT: scripts/cloudrun --owner main, explicit sha, kinds test, recidentity, mechrows (rows you added or whose site the merge moved), name capu4d6.
Leave test and mechrows capu4d5 and axes capu4d4c running. Prove by ls-remote.
DELIVER: capu4d6_report.md, at most 45 lines, `scripts/lanecheck capu4d6` passes, committed, then end.
