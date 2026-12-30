# S5905 ([ENG-TDFA] step T2, lane tagt2, 2026-12-29) -- A loop's writes are forgotten when the loop ends at the match's end (design plant `loopend`).
# Meant for `(?:.b|(a))*(a)` (tests/captures/finish_pops.py).
SAB_ID="S5905-finish-c-loop-writes-lost-at-the-end"
SAB_FILE="src/gen/emit_finish.c"
SAB_SUITES="moving"
SAB_DESC=$'a loop\'s writes are forgotten when the loop ends at the match\'s end (design plant `loopend`)'
SAB_DOC_FIGURE="docs/dev/lanes/tagt2_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5905"
SAB_REACH=$'"$PCREC" --engine=dfa --features all -p rx -o - --pattern $\'(?:.b|(a))*(a)\' | grep -F "__groups(const" >/dev/null && echo REACH-FINISH-C'
SAB_REACH_EXPECT="REACH-FINISH-C"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'            write_ops(w, r->loop[s], "        ");\n'
SAB_AFTER=$'            pcrec_sb_puts(w->b, "        if (at < match_end) {\\n");   /* SABOTAGE S5905 */\n            write_ops(w, r->loop[s], "        ");\n            pcrec_sb_puts(w->b, "        }\\n");\n'
