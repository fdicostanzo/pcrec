# S5924 ([ENG-TDFA] step T2, lane tagt2fix, 2026-12-29; review r418) -- Match-here of a pattern with moving groups answers at a start inside a character.
# Meant for `(?m)^(.*),(.*)$` (tests/captures/finish_pops.py, or the check the suite word names).
SAB_ID="S5924-match-here-by-the-span-without-the-start-guard"
SAB_FILE="src/gen/emit_comb.c"
SAB_SUITES="moving"
SAB_DESC=$'match-here of a pattern with moving groups answers at a start inside a character'
SAB_DOC_FIGURE="docs/dev/lanes/tagt2fix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5924"
SAB_REACH=$'"$PCREC" --engine=dfa --features all -p rx -o - --pattern $\'(?m)^(.*),(.*)$\' | grep -F $\'    int found = rx__span(ctx->\' >/dev/null && echo REACH-FINISH-C'
SAB_REACH_EXPECT="REACH-FINISH-C"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'    if (cx->job->finish)\n        pcrec_emit_startpos_guard(cx, c, "    ", "ctx->pos", "ctx->subject", "ctx->len", true);\n'
SAB_AFTER=$'    /* SABOTAGE S5924 */\n'
