# S5439 ([ENG-TDFA] U4c, lane capu4c; docs/design/dfa_engine/fixcap_design.md sections 4.4, 4.6) -- group_offsets: a group's end, counted from the match's start, forgets the group's own width.
# Detector: tests/captures/run_fixed_captures.sh (every group on every entry against libpcre2; the refusals' whole messages).
SAB_ID="S5439-end-from-start-drops-width"
SAB_FILE="src/facts/groups.c"
SAB_SUITES="fixedcaps"
SAB_DESC='group_offsets: a group'"'"'s end, counted from the match'"'"'s start, forgets the group'"'"'s own width'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5439."
SAB_REACH='"$PCREC" --features all --engine=dfa -p rx -o "$REACH_TMP/o.c" --pattern "foo(bar)" && grep -q "^#define RX_NCAPS [23]" "$REACH_TMP/o.c" && echo REACH-GROUP-ON-DFA'
SAB_REACH_EXPECT="REACH-GROUP-ON-DFA"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='if ((k = go_add(so, w)) >= 0) o->end'
SAB_AFTER='if ((k = go_add(so, 0)) >= 0) /* SABOTAGE S5439 */ o->end'
