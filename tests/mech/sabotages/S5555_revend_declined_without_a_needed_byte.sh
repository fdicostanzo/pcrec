# S5555 -- [caret U-A3] no pattern that moved to the one-pass search is read back from the text's end, a needed byte stated or not.
#
# WHAT IT BREAKS. `(?:^|\s)(\w+)$` reads its whole text forward, where the end answers.
#
# WHERE IT IS SEEN. tests/codegen/run_fallback_table.sh section (g): one_pass_caret_check.py, SHAPES.
SAB_ID="S5555-revend-declined-without-a-needed-byte"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="fallbacktable"
SAB_DESC='no pattern that moved to the one-pass search is read back from the text'\''s end, a needed byte stated or not'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5555."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return pcrec_scan_choice_of(cx)->front &&
           (pcrec_fact_req_byte(cx) >= 0 ||
            pcrec_fact_req_whole_run(cx)->whole_len >= 2);'
SAB_AFTER='    return pcrec_scan_choice_of(cx)->front;   /* SABOTAGE S5555 */'
