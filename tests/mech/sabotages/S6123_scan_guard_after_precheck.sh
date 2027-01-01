# S6123 (K290, lane k290fix 2027-01-01) -- review r452 F1 planted back on the scan body: the seed writers write the test, after the
# pre-check. No answer moves (only a sanitizer sees the read), so the detector is the [K290] order check.
SAB_ID="S6123-scan-guard-after-precheck"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="codegen"
SAB_DESC="the scan body tests the start only after the necessary-text pre-check, which reads before the buffer for a start near SIZE_MAX"
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6123."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            emit_range_guard(c, &dfa_dir_forward);   /* [K290] scan front */
            fwd.front_tested = true;'
SAB_AFTER='            (void)0;   /* SABOTAGE S6123 */'
