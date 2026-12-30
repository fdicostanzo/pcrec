# S5935 ([ENG-TDFA] step T2, lane tagt2fix, 2026-12-29; review r418) -- A walk over the code limit by itself is not refused at once, and the refusal does not name the groups.
# Meant for `((a)|ab){0,20}c` (tests/captures/finish_pops.py, or the check the suite word names).
SAB_ID="S5935-finish-c-over-the-code-limit-tries-every-rung"
SAB_FILE="src/gen/emit_finish.c"
SAB_SUITES="fixedcaps"
SAB_DESC=$'a walk over the code limit by itself is not refused at once, and the refusal does not name the groups'
SAB_DOC_FIGURE="docs/dev/lanes/tagt2fix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5935"
SAB_REACH=$'"$PCREC" --engine=dfa --features all -p rx -o - --pattern $\'((a)|ab){0,2047}c\' 2>&1 | grep -E \'cannot report|bytes of emitted code\' >/dev/null && echo REACH-FINISH-C'
SAB_REACH_EXPECT="REACH-FINISH-C"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'        if (w->b->len > cap)\n'
SAB_AFTER=$'        if (false && w->b->len > cap)   /* SABOTAGE S5935 */\n'
