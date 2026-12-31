# S5906 ([ENG-TDFA] step T2, lane tagt2, 2026-12-29) -- A loop's writes run although the loop made no pass.
# Meant for `(a)(?1)(b)*` (tests/captures/finish_pops.py).
SAB_ID="S5906-finish-c-loop-writes-without-a-pass"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="moving"
SAB_DESC=$'a loop\'s writes run although the loop made no pass'
SAB_DOC_FIGURE="docs/dev/lanes/tagt2_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5906"
SAB_REACH=$'"$PCREC" --engine=dfa --features all -p rx -o - --pattern $\'(a)(?1)(b)*\' | grep -F "__groups(const" >/dev/null && echo REACH-FINISH-C'
SAB_REACH_EXPECT="REACH-FINISH-C"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'    pcrec_sb_printf(b, "    if (at < %s && %s) {\\n", w->m->end, test);\n    pcrec_sb_printf(b, "        do at++; while (at < %s && %s);\\n", w->m->end, test);\n'
SAB_AFTER=$'    pcrec_sb_puts(b, "    {\\n");   /* SABOTAGE S5906 */\n    pcrec_sb_printf(b, "        while (at < %s && %s) at++;\\n", w->m->end, test);\n'
