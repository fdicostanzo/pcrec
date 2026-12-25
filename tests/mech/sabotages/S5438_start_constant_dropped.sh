# S5438 ([ENG-TDFA] U4c, lane capu4c; docs/design/dfa_engine/fixcap_design.md sections 4.4, 4.6) -- the S + k arm of the per-group fill writes the match's start without the constant.
# Detector: tests/captures/run_fixed_captures.sh (every group on every entry against libpcre2; the refusals' whole messages).
SAB_ID="S5438-start-constant-dropped"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="fixedcaps"
SAB_DESC='the S + k arm of the per-group fill writes the match'"'"'s start without the constant'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5438."
SAB_REACH='"$PCREC" --features all --engine=dfa -p rx -o "$REACH_TMP/o.c" --pattern "foo(bar)" && grep -q "^#define RX_NCAPS [23]" "$REACH_TMP/o.c" && echo REACH-GROUP-ON-DFA'
SAB_REACH_EXPECT="REACH-GROUP-ON-DFA"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                if (b[j]->k)
'
SAB_AFTER='                if (b[j]->k && !from_start)   /* SABOTAGE S5438 */
'
