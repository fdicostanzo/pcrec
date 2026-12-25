# S5465 -- [K262] THE SAME DEFECT AT THE SECOND READER (src/gen/emit_dfa.c,
# `req_dominated_applies`): a walk that asks for no pre-check (`rev-end`) drops
# it in front of the VM whatever its scan proves.
SAB_ID="S5465-backward-scan-not-asked-for-proof"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="prechecks harness"
SAB_HARNESS_TARGET="tests/lookaround/k262_needed_proof.rxt"
SAB_DESC="the dominated row drops the needed-byte test for every backward scan, so where the scan in front of the VM finds too much a text without the needed bytes is tried from every start and gives up instead of answering no match"
SAB_REACH='"$PCREC" --features all -fprefilter-collapse -p rx -o "$REACH_TMP/o.c" --pattern "([a-z]+)+@{3}\$" && grep -q "^#define RX_DFA_SCAN \"rev-end\"" "$REACH_TMP/o.c" && grep -q "^#define RX_REQ_WHY \"emitted\"" "$REACH_TMP/o.c" && echo REACH-K262-REVEND-KEEPS-TEST'
SAB_REACH_EXPECT="REACH-K262-REVEND-KEEPS-TEST"
SAB_COUNT=1
SAB_BEFORE='== CLP_SELF && scan_proves_needed(s->cx)) return true;'
SAB_AFTER='== CLP_SELF) return true;   /* SABOTAGE S5465 */'
