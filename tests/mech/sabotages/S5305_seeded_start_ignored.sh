#!/usr/bin/env bash
# S5305 (K249, lane needbyte) -- THE STATES AN ATTEMPT PAST POSITION 0 BEGINS IN ARE NOT ASKED. No answer moves:
# tests/litscan/needed_level.py (arm memfnreach) is the detector.
SAB_ID='S5305-seeded_start_ignored'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='memfnreach'
SAB_DESC='on the attempt route the scan counts although an attempt after a newline runs ahead of it and can read the whole text'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5305.'
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern "(?m)^(?:a|(?<=\\n)b[^\\n]*)\\n" && grep -q "define RX_DFA_SCAN \"attempt\"" "$REACH_TMP/o.c" && grep -q "define RX_REQ_WHY \"emitted\"" "$REACH_TMP/o.c" && echo REACH-S5305'
SAB_REACH_EXPECT='REACH-S5305'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (dfa_runs_without(d, it.state, q, seen, stack)) return true;'
SAB_AFTER='        if (0 && dfa_runs_without(d, it.state, q, seen, stack)) return true;   /* SABOTAGE S5305 */'
