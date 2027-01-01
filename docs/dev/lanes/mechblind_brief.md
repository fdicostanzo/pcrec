LANE mechblind (sonnet): planted bugs that went blind when fixed-place groups became the default, and four time limits

Read docs/dev/lanes/BOILERPLATE.md FIRST and follow it.
Scope: only /home/pcrec/projects/pcrec; scratch only under $PCREC_TMPDIR/scratch/mechblind/. Worktree: /home/pcrec/projects/pcrec/worktrees/mechblind (branch lane/mechblind, from main 35646f20d).
TIER: sonnet. IDS: K291, K292; no new sabotage rows, no decision. BUILD GO: bugs in tests, standing (D203).
PART 1, THE CLASS. The cloud mech run at c51bc6c0a (53122420146, still running) has S4481, S3077, S780 UNDETECTED. All three plant a defect that only a VM HYBRID shows (the DFA searches, the VM
finishes). FACT for S4481 (tried in a borrowed tree): its witness ((?<=xyz)a+xyz) still stamps RX_ENGINE "vm" and RX_VM_PREFILTER "hybrid", but the finisher table (src/opt/select_engine.c,
finisher_rows; fit.search, fit.chosen) now lets the DFA finish its SEARCH, so the plant changes nothing. ((?<=xyz)a+xyz)+ and (?>(?<=xyz)a+)xyz still see the plant, by an earlier internal error
(src/core/compile.c, "the machines hold a checker and the attempt records no lookaround").
 a. CONFIRM the cause for S3077 and S780, each by its own plant (scripts/borrowtree --patch); a different cause is its own line in the report.
 b. CENSUS: every row of tests/mech/sabotages whose header, SAB_DESC, REACH or witness speaks of a hybrid, a prefilter or a VM search, or whose witness is a pattern with fixed groups: does fit.search
    of its witness still go to the engine its plant sits in? Say how you read it (a stamp if one tells it, else the finisher trace), count them, and RUN the suspects here with the matrix.
    LOOK at the other half too: a test (not a plant) that says it covers a hybrid and no longer does: run_product_emit.sh's HYBRIDS, run_handoff_reach.sh, the revend and revtwin suites.
 c. MEND: a witness that stays on the path, or the deny that keeps the old path, whichever the suite already has. The old witness STAYS as a second cell where it covers the new path. REACH must
    prove the PATH (who finishes the search), not only the stamp, so that the next default move makes the row UNREACHED instead of blind. Every mended row DETECTED, red for its stated reason.
 K291 in known_issues.md: the class, the counts, FIXED.
PART 2, LIMITS. Cloud machines ran about three times slower than usual on 2027-01-01 and four limits fired on green code: tests/vm/run_subject_ceiling.sh (1200 s; 31 s here), run_simd_floor.sh (2400 s;
measured 2310 to 2534 s there), the mech matrix's clean full-corpus run (3600 s: S3822 "no-count"), the axes shard (150 min). K292. Mend as a class: a suite's own limit that fires prints
"TIMEOUT after N s (not a verdict on the code)" and is told apart from a FAIL by the cloud's gather, and these limits are at least four times the slowest measurement. For axes and mech read
scripts/cloudrun, tests/ci/cloud_units_plan.py and .github/workflows/cloud-test.yml: what sets the job limit, and would more shards or a larger limit cure it. Keep it small: no new mechanism if an
argument or a constant does it; if it needs one, describe it in the report and stop there. The generated-code compile limit (D45) is not yours.
LOGS: /var/tmp/pcrec-pcrec/scratch/main-land/mech{13,21,22,29,40}.log, /var/tmp/pcrec-pcrec/scratch/main-land/ub3.log (read-only).
NEIGHBOURS: lane/walkerc and lane/k287 (unlanded) touch tests/mech and temp-file lines; change only the lines you need.
STOP RULE: a blind row that hides a real wrong answer or a product bug: stop, report it at once. PREMISE TEST: (a) for S780 and S3077.
BOX: shared, at most -j10, heavy runs under scripts/boxlock; a compile job of the kit may run today; nothing of yours runs after 19:45.
OWED RUNS: local: strict, the touched suites, every touched row. Cloud from the final commit, owner mechblind, explicit sha: test, mechrows (every touched row, 30 a run). Prove each by its
`git ls-remote` line; do not wait for verdicts.
DELIVER: docs/dev/lanes/mechblind_deliver.txt (written). End only on `lanecheck: DONE rc=0`.
REPLY: under 1.5k chars, a SendMessage to the manager, complete on its own, then END.
