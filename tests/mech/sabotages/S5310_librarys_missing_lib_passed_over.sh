# S5310 -- lane inputfix, 2026-12-24. K246: a library's own `lib` line that names no file is passed over, as if some caller refused it.
# Witness: tests/rxtsource/run_rxtsource_tests.sh, the K246 rows.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5310
SAB_ID="S5310-librarys-missing-lib-passed-over"
SAB_FILE="src/parse/rxt_source.c"
SAB_SUITES="rxtsource"
SAB_DESC='a lib line in a library that names no file is skipped; only the entry file is held to the rule'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5310."
SAB_REACH_POP='tests/rxtsource/run_rxtsource_tests.sh|lp_refuse "K246 a library|3'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (!rp)
            return rxt_fail('
SAB_AFTER='        if (!rp && s != cl->root) continue;   /* SABOTAGE S5310 */
        if (!rp)
            return rxt_fail('
