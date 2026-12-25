# S5436 ([ENG-TDFA] U4c, lane capu4c; docs/design/dfa_engine/fixcap_design.md sections 4.4, 4.6) -- the E - k arm of the per-group fill adds the constant instead of taking it off, so a group counted from the match's end lands past it.
# Detector: tests/captures/run_fixed_captures.sh (every group on every entry against libpcre2; the refusals' whole messages).
SAB_ID="S5436-end-constant-added"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="fixedcaps"
SAB_DESC='the E - k arm of the per-group fill adds the constant instead of taking it off, so a group counted from the match'"'"'s end lands past it'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5436."
SAB_REACH='"$PCREC" --features all --engine=dfa -p rx -o "$REACH_TMP/o.c" --pattern "x[a-z]*(ab)" && grep -q "^#define RX_NCAPS [23]" "$REACH_TMP/o.c" && echo REACH-GROUP-ON-DFA'
SAB_REACH_EXPECT="REACH-GROUP-ON-DFA"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='from_start ? '"'"'+'"'"' : '"'"'-'"'"', b[j]->k);'
SAB_AFTER=''"'"'+'"'"', b[j]->k);   /* SABOTAGE S5436 */'
