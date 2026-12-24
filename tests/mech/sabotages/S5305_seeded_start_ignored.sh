#!/usr/bin/env bash
# S5305 (K249, lane needbyte) -- THE STATES A LATER CALL BEGINS IN ARE NOT ASKED. No answer moves:
# tests/litscan/needed_level.py (arm memfnreach) is the detector.
SAB_ID='S5305-seeded_start_ignored'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='memfnreach'
SAB_DESC='the start scan counts for a call that begins in another start state, which never runs it'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5305.'
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern "\\bab(?:cab)*d" && grep -q "define RX_DFA_SCAN \"unanchored\"" "$REACH_TMP/o.c" && grep -q "define RX_REQ_WHY \"emitted\"" "$REACH_TMP/o.c" && echo REACH-S5305'
SAB_REACH_EXPECT='REACH-S5305'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (dfa_runs_without(d, it.state, q, parked, seen, stack)) return false;'
SAB_AFTER='        if (0 && dfa_runs_without(d, it.state, q, parked, seen, stack)) return false;   /* SABOTAGE S5305 */'
