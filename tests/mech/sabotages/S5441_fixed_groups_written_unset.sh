# S5441 ([ENG-TDFA] U4c, lane capu4c; docs/design/dfa_engine/fixcap_design.md sections 4.4, 4.6) -- the fill table's unset-loop row takes the fixed verdict too, so every fixed group is reported unset.
# Detector: tests/captures/run_fixed_captures.sh (every group on every entry against libpcre2; the refusals' whole messages).
SAB_ID="S5441-fixed-groups-written-unset"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="fixedcaps"
SAB_DESC='the fill table'"'"'s unset-loop row takes the fixed verdict too, so every fixed group is reported unset'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5441."
SAB_REACH='"$PCREC" --features all --engine=dfa -p rx -o "$REACH_TMP/o.c" --pattern "foo(bar)" && grep -q "^#define RX_NCAPS [23]" "$REACH_TMP/o.c" && echo REACH-GROUP-ON-DFA'
SAB_REACH_EXPECT="REACH-GROUP-ON-DFA"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return cx->job->fit.caps_verdict == CAPV_DEAD ||'
SAB_AFTER='    return cx->job->fit.caps_verdict == CAPV_FIXED ||   /* SABOTAGE S5441 */
           cx->job->fit.caps_verdict == CAPV_DEAD ||'
