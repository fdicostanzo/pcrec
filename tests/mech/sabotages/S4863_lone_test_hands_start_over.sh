#!/usr/bin/env bash
# S4863 ([KEEP], R-58, lane keepbyte) -- THE START IS HANDED OVER UNDER lone-test. No answer moves:
# tests/litscan/lone_byte.py (arm memfnreach; counted loads and the emitted
# tests, tuning.md §2.59) is the detector.
SAB_ID='S4863-lone-test-hands-start-over'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='memfnreach'
SAB_DESC='the req-use handoff row no longer declines a lone test, so the start scan'"'"'s own landmark is searched for twice (`foo\d*,` and `(?<=ab|b)a` stamp REQ_HANDOFF 0)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4863.'
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern "foo\\d*," && grep -q "define RX_REQ_HANDOFF \"none\"" "$REACH_TMP/o.c" && echo REACH-LONE-NO-HANDOFF'
SAB_REACH_EXPECT='REACH-LONE-NO-HANDOFF'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (!req_admit_emits(adm) || adm == REQ_ADMIT_LONE_TEST)'
SAB_AFTER='    if (!req_admit_emits(adm))   /* SABOTAGE S4863 */'
