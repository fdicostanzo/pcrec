# S5440 ([ENG-TDFA] U4c, lane capu4c; docs/design/dfa_engine/fixcap_design.md sections 4.4, 4.6) -- group_offsets: a group's start, counted from the match's end, forgets the group's own width.
# Detector: tests/captures/run_fixed_captures.sh (every group on every entry against libpcre2; the refusals' whole messages).
SAB_ID="S5440-start-from-end-drops-width"
SAB_FILE="src/facts/groups.c"
SAB_SUITES="fixedcaps"
SAB_DESC='group_offsets: a group'"'"'s start, counted from the match'"'"'s end, forgets the group'"'"'s own width'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5440."
SAB_REACH='"$PCREC" --features all --engine=dfa -p rx -o "$REACH_TMP/o.c" --pattern "x[a-z]*(ab)" && grep -q "^#define RX_NCAPS [23]" "$REACH_TMP/o.c" && echo REACH-GROUP-ON-DFA'
SAB_REACH_EXPECT="REACH-GROUP-ON-DFA"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='else if ((k = go_add(eo, w)) >= 0) o->start'
SAB_AFTER='else if ((k = go_add(eo, 0)) >= 0) /* SABOTAGE S5440 */ o->start'
