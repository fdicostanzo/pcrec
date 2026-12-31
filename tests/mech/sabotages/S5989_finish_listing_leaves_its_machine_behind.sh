# S5989 (K283, lane k283, 2026-12-30) -- A build keeps the earlier build's state count and hash table: the attach builds
# into the machine the finish listing left.
# Red on the lever-alone patterns of tests/captures/finish_check.py that have a finish: the attach interns into the
# listing's states, so the trace of its build no longer says what a plain compile's says. (A declined build's arrays
# are dropped at its landing, K284, S6000, so the declined cases do not see this row.)
SAB_ID="S5989-finish-listing-leaves-its-machine-behind"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="finish"
SAB_DESC='a DFA build keeps the state count and hash table of the one before'
SAB_DOC_FIGURE="docs/dev/lanes/k283_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5989"
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=finish-listing --features all --engine=dfa -p rx -o - --pattern "(a*)(b*)" 2>&1 | grep -Fx "finish-listing begin finish-search" >/dev/null && echo REACH-FINISH'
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
