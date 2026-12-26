# S5482 -- [K262] A PROVEN BYTE STATED BEHIND THE SCAN (src/gen/emit_dfa.c,
# `req_pres_spans`; review r379 A): the test behind the scan states the bytes
# the scan proves too, beside the ones it does not. The kit picks its leading
# byte among all of them, drops that pick as proven, and the pre-check has a
# rest and nothing in front of it: a legal pattern ends in an internal error.
SAB_ID="S5482-test-behind-scan-states-proven-byte"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/lookaround/k262_needed_proof.rxt"
SAB_DESC="the pre-check behind the scan states the bytes the scan proves beside the ones it does not, so the leading byte can be a proven one, nothing leads the test and a legal pattern is refused with an internal error"
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern "Z(\\w+)(?<=(s))" && grep -q "^#define RX_VM_PREFILTER \"hybrid\"" "$REACH_TMP/o.c" && grep -q "^#define RX_REQ_WHY \"emitted\"" "$REACH_TMP/o.c" && echo REACH-K262-MIXED-SET'
SAB_REACH_EXPECT="REACH-K262-MIXED-SET"
SAB_COUNT=1
SAB_BEFORE='        if (ask == REQ_ASK_BEHIND && proven[b]) own.bits'
SAB_AFTER='        if (0 && ask == REQ_ASK_BEHIND && proven[b]) own.bits   /* SABOTAGE S5482 */'
