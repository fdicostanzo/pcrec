# S5989 (K283, lane k283, 2026-12-30) -- A build keeps the earlier build's state count and hash table: the attach builds
# into the machine the finish listing left.
# Red on the lever-alone patterns of tests/captures/finish_check.py.
SAB_ID="S5989-finish-listing-leaves-its-machine-behind"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="finish"
SAB_DESC='a DFA build keeps the state count and hash table of the one before'
SAB_DOC_FIGURE="docs/dev/lanes/k283_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5989"
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=finish-listing --features all --engine=dfa -p rx -o - --pattern "((a)|ab){0,3000}c" 2>&1 | grep -Fx "finish-listing declined the machine that finds them is over a limit (4096 states)" >/dev/null && echo REACH-FINISH'
SAB_REACH_EXPECT="REACH-FINISH"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    free(d->tab);
    d->tab = NULL;
    d->tabcap = 0;
    d->n = 0;
'
SAB_AFTER='    /* SABOTAGE S5989 */
'
