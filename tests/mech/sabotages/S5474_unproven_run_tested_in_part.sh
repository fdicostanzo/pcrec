# S5474 -- [K262] THE DEFECT AT THE THIRD READER (src/gen/emit_dfa.c,
# `req_pres_spans`; review r377 F1): the needed bytes are stated OPTIONAL
# wherever a DFA scan runs, whatever that scan proves. The kit then tests the
# best 8-byte window of a longer run, which can be the part the scan proves
# already: the test passes and the attempts spend the budget.
SAB_ID="S5474-unproven-run-tested-in-part"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/lookaround/k262_needed_proof.rxt"
SAB_DESC="the needed bytes are stated OPTIONAL behind or ahead of any DFA scan, so of a run over 8 bytes only a window is tested even where the scan does not prove the rest, and a text that holds the window and not the run gives up instead of answering no match"
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern "([a-z]+)+qxjzqxj@eeeee\$(?=(\n))" && grep -q "^#define RX_VM_PREFILTER \"hybrid\"" "$REACH_TMP/o.c" && grep -q "^#define RX_REQ_WHY \"emitted\"" "$REACH_TMP/o.c" && echo REACH-K262-LONG-RUN'
SAB_REACH_EXPECT="REACH-K262-LONG-RUN"
SAB_COUNT=1
SAB_BEFORE='    mf_need need = scan_proves_needed(cx) ? MF_OPTIONAL : MF_REQUIRED;'
SAB_AFTER='    mf_need need = site_kind_of(cx, SKS_PRE) == MF_SK_VM_ATTEMPT ? MF_REQUIRED : MF_OPTIONAL;   /* SABOTAGE S5474 */'
