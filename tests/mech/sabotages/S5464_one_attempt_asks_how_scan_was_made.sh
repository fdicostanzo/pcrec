# S5464 -- [K262] THE DEFECT ITSELF (src/gen/emit_dfa.c, `req_behind_scan_applies`):
# the one-attempt row decides alone, and it asks how the scan in front was made (not count-collapsed) and not
# whether it refuses a text without the needed bytes. A scan with a lookaround
# erased accepts such a text and the one attempt backtracks through its budget:
# a give-up where the answer is no match (D158).
SAB_ID="S5464-one-attempt-asks-how-scan-was-made"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="prechecks harness"
SAB_HARNESS_TARGET="tests/lookaround/k262_needed_proof.rxt"
SAB_DESC="the one-attempt row drops the needed-byte test behind any hybrid that is not count-collapsed, so behind a scan whose lookaround was erased a text without the needed run reaches the backtracking attempt and gives up instead of answering no match"
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern "^(?=([a-z]+)+@)a(?=(@))" && grep -q "^#define RX_VM_PREFILTER \"hybrid\"" "$REACH_TMP/o.c" && grep -q "^#define RX_REQ_WHY \"emitted\"" "$REACH_TMP/o.c" && echo REACH-K262-ANCHORED-KEEPS-TEST'
SAB_REACH_EXPECT="REACH-K262-ANCHORED-KEEPS-TEST"
SAB_COUNT=1
SAB_BEFORE='    if (!req_one_attempt_applies(s) && !req_dominated_applies(s) && !req_untestable_applies(s))'
SAB_AFTER='    if (req_one_attempt_applies(s)) return false;   /* SABOTAGE S5464 */
    if (!req_dominated_applies(s) && !req_untestable_applies(s))'

# RE-AIMED 2026-12-25 (lane k262fix2, r379), intent re-verified: the test is kept by the row `behind-scan`, asked before `one-attempt`; the plant lets `one-attempt` drop it again.
