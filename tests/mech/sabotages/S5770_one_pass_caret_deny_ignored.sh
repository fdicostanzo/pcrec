# S5770 ([ENG-ABS-CARET] U-A4, lane caretua4; docs/spec/tuning.md section 2.64) -- the public denial is not read: `-fno-one-pass-caret` gives the one-pass search.
#
# WHERE IT IS SEEN. tests/codegen/run_fallback_table.sh section (g): one_pass_caret_check.py, ANSWERS ("the switch does not move it") and SHAPES.
SAB_ID="S5770-one-pass-caret-deny-ignored"
SAB_FILE="src/opt/scan_choice.c"
SAB_SUITES="fallbacktable"
SAB_DESC='the scan-choice table passes over no denied row: `-fno-one-pass-caret` gives the one-pass search'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5770."
SAB_REACH='"$PCREC" --features all -fno-one-pass-caret -p rx -o - --pattern "(?:^|b)[a-c]+\\d" | grep "^#define RX_DFA_SCAN \"attempt\"" >/dev/null && echo REACH-DENIED-ORDINARY'
SAB_REACH_EXPECT="REACH-DENIED-ORDINARY"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return pcrec_opt_has(q->cx->opt, r->deny);'
SAB_AFTER='    (void)q; (void)r; return false;   /* SABOTAGE S5770 */'
