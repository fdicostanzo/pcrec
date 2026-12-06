#!/usr/bin/env bash
# S4410 (K179, lane k179fix, 2026-12-06) -- THE NFA-CAP CROSSING NO LONGER WRITES [SEL-1]'s OVERFLOW
# RECORD. src/ir/nfa.c's `cx_note_nfa_overflow` leaves `dfa_overflowed` false, so the refusal
# arrives at the fallback ladder as an unlabelled `other` arrival and every overflow row
# (sel1-collapse, sel1-drop) is transparent to it: `a{0,65535}b` refuses under --engine=auto
# again, as before K179.
# Detector (arm fallbacktable): tests/codegen/run_fallback_table.sh (a)'s seq-nfaovf (refused,
# expected to compile) and att-nfaovf; the answer cells tests/size/size_decline_nfa.rxt go red too.
# The REACH proves the witness takes the path on the unplanted tree: its artifact's ENGINE_WHY is
# the NFA overflow text.
SAB_ID='S4410-nfa-cap-overflow-label-dropped'
SAB_FILE='src/ir/nfa.c'
SAB_SUITES='fallbacktable'
SAB_DESC='the NFA state cap crossing writes no overflow record (dfa_overflowed stays false), so auto refuses a pattern the VM compiles instead of declining to it'
SAB_DOC_FIGURE='Validated by plant at landing (docs/dev/lanes/k179fix_report.md, Plants); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4410.'
SAB_REACH='"$PCREC" -p rx -o - --pattern "a{0,65535}b" 2>/dev/null | grep -c "ENGINE_WHY \"dfa overflowed: >131072 NFA states"'
SAB_REACH_EXPECT='1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    cx->dfa_overflowed = true;'
SAB_AFTER='    cx->dfa_overflowed = false;   /* SABOTAGE S4410 */'
