# S5989 (K283, lane k283, 2026-12-30) -- The listing leaves its machine behind for the attach, which builds into it again.
# Red on the lever-alone patterns of tests/captures/finish_check.py.
SAB_ID="S5989-finish-listing-leaves-its-machine-behind"
SAB_FILE="src/opt/mark_finish.c"
SAB_SUITES="finish"
SAB_DESC='the finish listing leaves its machine in Job.fdfa for the attach'
SAB_DOC_FIGURE="docs/dev/lanes/k283_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5989"
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=finish-listing --features all --engine=dfa -p rx -o - --pattern "((a)|ab){0,3000}c" 2>&1 | grep -F "finish-listing declined" >/dev/null && echo REACH-FINISH'
SAB_REACH_EXPECT="REACH-FINISH"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    free(d->st);
    free(d->tab);
    memset(d, 0, sizeof *d);
'
SAB_AFTER='    /* SABOTAGE S5989 */
'
