# S5469 -- [K262] THE TEST'S PLACE (src/gen/emit_dfa.c,
# `pcrec_req_test_after_scan`): the test kept behind a scan that proves nothing
# of the needed bytes stands in front of that scan. Every answer stays; a text
# the scan refuses after a few bytes is read to its end first.
SAB_ID="S5469-unproven-test-before-scan"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="prechecks"
SAB_DESC="the needed-byte test that a scan does not make redundant is emitted in front of that scan and not behind it, so a text the scan refuses at once is read to its end on every call"
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern "^(?=([a-z]+)+@)a(?=(@))" && grep -q "^#define RX_REQ_WHY \"emitted\"" "$REACH_TMP/o.c" && grep -q "^#define RX_REQ_HANDOFF \"none\"" "$REACH_TMP/o.c" && echo REACH-K262-TEST-AFTER-SCAN'
SAB_REACH_EXPECT="REACH-K262-TEST-AFTER-SCAN"
SAB_COUNT=1
SAB_BEFORE='    if (!pcrec_artifact_has_dfa_scan(cx) || scan_proves_needed(cx)) return false;'
SAB_AFTER='    if (cx) return false;   /* SABOTAGE S5469 */
    if (!pcrec_artifact_has_dfa_scan(cx) || scan_proves_needed(cx)) return false;'
