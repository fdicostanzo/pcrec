# S5556 -- [caret U-A3] the read back from the text's end is declined for a needed byte and not for a needed run without one.
#
# WHAT IT BREAKS. `(?:^|\s)(?i:todo)(\w*)$` loses the test for its run, whose letters have two cases.
#
# WHERE IT IS SEEN. tests/codegen/run_fallback_table.sh section (g): one_pass_caret_check.py, PRICES and SHAPES.
SAB_ID="S5556-revend-asks-no-needed-run"
SAB_FILE="src/facts/facts.c"
SAB_SUITES="fallbacktable"
SAB_DESC='the read back from the text'\''s end is declined for a needed byte and not for a needed run without one'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5556."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return pcrec_fact_req_byte_stated(cx) >= 0 ||
           pcrec_fact_req_whole_run_stated(cx)->whole_len >= 2;'
SAB_AFTER='    return pcrec_fact_req_byte_stated(cx) >= 0;   /* SABOTAGE S5556 */'
