# S5334 -- lane readfix, 2026-12-24. K251: a wrong pin on a file whose own lines refuse is accepted.
# Witness: tests/code/run_code_tests.sh, the K251 rows.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5334
SAB_ID="S5334-broken-fragments-pin-passed-over"
SAB_FILE="src/parse/rxt_source.c"
SAB_SUITES="code"
SAB_DESC='an include line whose file does not parse is no edge of the reach graph, so its pin is never looked at'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5334."
SAB_REACH_POP='tests/code/run_code_tests.sh|refuse "K251 \.\.\. and on|2'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        RxtSource *f = r->file;
        const RxtReachEdge e = {'
SAB_AFTER='        RxtSource *f = r->file;
        if (f->failed) continue;   /* SABOTAGE S5334 */
        const RxtReachEdge e = {'
