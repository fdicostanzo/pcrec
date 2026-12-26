# S5484 -- [K262] A RUN TOO DEAR TO SEARCH FOR IS NOT TESTED AT ALL (src/gen/emit_dfa.c,
# `req_behind_scan_applies`): `untestable` decides alone. In front of the scan
# such a run is no saving; behind a scan that does not prove it the test is
# still what keeps a text without it from the attempts.
SAB_ID="S5484-untestable-drops-the-proof"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="prechecks harness"
SAB_HARNESS_TARGET="tests/lookaround/k262_needed_proof.rxt"
SAB_DESC="the untestable row drops the test of a run made of wide classes also where the scan does not prove that run, so a text with a part of it gives up instead of answering no match"
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern "([a-z]+)+[0-9]{3}(?=(\\d))" && grep -q "^#define RX_VM_PREFILTER \"hybrid\"" "$REACH_TMP/o.c" && grep -q "^#define RX_REQ_WHY \"emitted\"" "$REACH_TMP/o.c" && echo REACH-K262-CLASS-RUN'
SAB_REACH_EXPECT="REACH-K262-CLASS-RUN"
SAB_COUNT=1
SAB_BEFORE='    if (!req_one_attempt_applies(s) && !req_dominated_applies(s) && !req_untestable_applies(s))'
SAB_AFTER='    if (!req_one_attempt_applies(s) && !req_dominated_applies(s))   /* SABOTAGE S5484 */'
