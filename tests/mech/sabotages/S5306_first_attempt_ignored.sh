#!/usr/bin/env bash
# S5306 (K249, lane needbyte) -- THE ATTEMPT AHEAD OF THE SCAN IS NOT ASKED. No answer moves:
# tests/litscan/needed_level.py (arm memfnreach) is the detector.
SAB_ID='S5306-first_attempt_ignored'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='memfnreach'
SAB_DESC='on the attempt route the scan counts although the first attempt runs ahead of it and can read the whole text'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5306.'
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern "(?m)^(?:a|\\Ab[^\\n]*)\\n" && grep -q "define RX_DFA_SCAN \"attempt\"" "$REACH_TMP/o.c" && grep -q "define RX_REQ_WHY \"emitted\"" "$REACH_TMP/o.c" && echo REACH-S5306'
SAB_REACH_EXPECT='REACH-S5306'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (attempt && dfa_runs_without(d, d->s0, q, parked, seen, stack)) return false;'
SAB_AFTER='    if (0 && attempt && dfa_runs_without(d, d->s0, q, parked, seen, stack)) return false;   /* SABOTAGE S5306 */'
