# S6020 ([ENG-TDFA] U4d-iv, lane capu4d7; D257, TEMPORARY: goes with the row it guards) -- the window search takes a pattern with groups whose places all admit more than two byte values.
# Detector: tests/captures/run_split.sh (its text part asks libpcre2 how many byte values each place admits, and holds the scan to the answer).
SAB_ID="S6020-kept-scan-row-gone-from-cover"
SAB_FILE="src/gen/known.c"
SAB_SUITES="vmfree"
SAB_DESC='the window search takes a pattern with groups whose places all admit more than two byte values'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6020."
SAB_REACH='"$PCREC" --features all -p rx -o - --pattern "([abc])[cde]" | grep "^#define RX_DFA_SCAN \"unanchored\"" >/dev/null && echo REACH-KEPT'
SAB_REACH_EXPECT="REACH-KEPT"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    { "C16", "narrow-place",  "machine",   cc_narrow },   /* TEMPORARY: D257 */'
SAB_AFTER='    /* SABOTAGE S6020 */ { "C16", "narrow-place",  "machine",   cc_utf8 },'
