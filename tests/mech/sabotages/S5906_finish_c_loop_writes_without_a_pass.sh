# S5906 ([ENG-TDFA] step T2, lane tagt2, 2026-12-29) -- A loop's writes run although the loop made no pass.
# Meant for `(a)(?1)(b)*` (tests/captures/finish_pops.py).
SAB_ID="S5906-finish-c-loop-writes-without-a-pass"
SAB_FILE="src/gen/emit_finish.c"
SAB_SUITES="moving"
SAB_DESC=$'a loop\'s writes run although the loop made no pass'
SAB_DOC_FIGURE="docs/dev/lanes/tagt2_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5906"
SAB_REACH=$'"$PCREC" --engine=dfa --features all -p rx -o - --pattern $\'(a)(?1)(b)*\' | grep -F "__groups(const" >/dev/null && echo REACH-FINISH-C'
SAB_REACH_EXPECT="REACH-FINISH-C"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'            pcrec_sb_printf(w->b, "    if (at < match_end%s%s) {\\n", n ? " && " : "", n ? test : "");\n            if (n) pcrec_sb_printf(w->b, "        do at++; while (at < match_end && %s);\\n", test);\n'
SAB_AFTER=$'            pcrec_sb_puts(w->b, "    {\\n");   /* SABOTAGE S5906 */\n            if (n) pcrec_sb_printf(w->b, "        while (at < match_end && %s) at++;\\n", test);\n'
