# S5925 ([ENG-TDFA] step T2, lane tagt2fix, 2026-12-29; review r418) -- The step over the last newline is taken over any last byte.
# Meant for `(?:(a)$|(a))(\n|b)` (tests/captures/finish_pops.py, or the check the suite word names).
SAB_ID="S5925-finish-c-last-byte-stepped-as-the-last-newline"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="moving"
SAB_DESC=$'the step over the last newline is taken over any last byte'
SAB_DOC_FIGURE="docs/dev/lanes/tagt2fix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5925"
SAB_REACH=$'"$PCREC" --engine=dfa --features all -p rx -o - --pattern $\'(?:(a)$|(a))(\\\\n|b)\' | grep -F $\'__groups(const\' >/dev/null && echo REACH-FINISH-C'
SAB_REACH_EXPECT="REACH-FINISH-C"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'write_if(w, last_newline(w), s->last_nl, true, "    ");'
SAB_AFTER=$'\n        write_if(w, pcrec_sb_fragf(&w->m->cx->arena, "at + 1 == %s", w->m->text_end),   /* SABOTAGE S5925 */\n                 s->last_nl, true, "    ");'
